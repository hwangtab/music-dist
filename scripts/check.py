# -*- coding: utf-8 -*-
"""제출 전 게이트. 남은 TODO와 규격을 검사한다.

사용: python scripts/check.py <slug>
종료코드 1이면 제출 불가.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ISRC_RE = re.compile(r"^KR-[A-Z0-9]{3}-\d{2}-\d{5}$")
DUR_RE = re.compile(r"^\d{1,2}:\d{2}$")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    slug = sys.argv[1] if len(sys.argv) > 1 else "k-another-me"
    base = ROOT / "artists" / slug
    rel = json.loads((base / "release.json").read_text(encoding="utf-8"))

    errors, warnings, oks = [], [], []

    def err(m):
        errors.append(m)

    def warn(m):
        warnings.append(m)

    def ok(m):
        oks.append(m)

    # 1) TODO 토큰
    raw = (base / "release.json").read_text(encoding="utf-8")
    todo = raw.count('"TODO"')
    if todo:
        err(f"release.json 에 TODO {todo}개 (곡 길이·ISRC)")
    else:
        ok("TODO 없음")

    # 2) 필수 필드
    for path in (
        "artist.realNameKo", "artist.nameKo", "artist.nameEn", "release.titleKo",
        "release.titleEn", "release.releaseDate", "release.titleTrack",
        "contact.managerName", "contact.phone", "contact.email",
        "cooperative.member",
    ):
        cur = rel
        for k in path.split("."):
            cur = cur.get(k) if isinstance(cur, dict) else None
        if not cur:
            err(f"필수값 비어 있음: {path}")

    # 3) 트랙 크레딧
    for t in rel["tracks"]:
        for k in ("lyrics", "composer", "arranger"):
            if not t.get(k) or t[k] == "TODO":
                err(f"트랙 {t['no']} {k} 없음")
        if t.get("titleTrack") not in ("Y", ""):
            err(f"트랙 {t['no']} 타이틀곡 표시가 Y가 아님")

    # 4) ISRC 형식
    for t in rel["tracks"]:
        v = t.get("isrc", "")
        if v and v != "TODO":
            if not ISRC_RE.match(v):
                err(f"ISRC 형식 오류: {v} (KR-XXX-YY-NNNNN)")
            else:
                ok(f"ISRC {v}")

    # 5) 곡 길이
    for t in rel["tracks"]:
        v = t.get("duration", "")
        if v and v != "TODO" and not DUR_RE.match(v):
            err(f"곡 길이 형식 오류: {v} (m:ss)")

    # 6) 이미지
    cover = base / "assets" / "cover.jpg"
    if cover.exists():
        w, h = Image.open(cover).size
        if min(w, h) < 1448:
            err(f"커버 해상도 부족: {w}x{h} (최소 1448)")
        else:
            ok(f"커버 {w}x{h}")
    else:
        err("assets/cover.jpg 없음")

    artist_img = base / "assets" / "artist.jpg"
    if artist_img.exists():
        w, h = Image.open(artist_img).size
        if max(w, h) < 1448:
            err(f"아티스트 사진 해상도 부족: {w}x{h}")
        else:
            ok(f"아티스트 사진 {w}x{h}")
    else:
        err("assets/artist.jpg 없음 (유통사 요구 3번)")

    # 7) 음원 — 유통사 규격은 WAV 44.1kHz/16bit(스테레오) + MP3 320kbps
    audio_dir = base / "out" / "audio"
    if audio_dir.exists():
        files = list(audio_dir.iterdir())
        wavs = [f for f in files if f.suffix.lower() == ".wav"]
        mp3s = [f for f in files if f.suffix.lower() == ".mp3"]
        if wavs:
            import wave as _wave

            with _wave.open(str(wavs[0]), "rb") as w:
                sr, bits, ch = w.getframerate(), w.getsampwidth() * 8, w.getnchannels()
                dur = w.getnframes() / float(sr)
            if sr != 44100 or bits != 16 or ch != 2:
                err(f"WAV 규격 불일치: {sr}Hz/{bits}bit/{ch}ch (유통사 요구 44.1kHz/16bit/2ch)")
            else:
                kbps = round(sr * bits * ch / 1000)
                ok(f"WAV {sr}Hz/{bits}bit/{ch}ch {kbps}kbps {int(dur // 60)}:{dur % 60:04.1f}")
            declared = rel.get("audio", {}).get("durationSeconds")
            if declared and abs(float(declared) - dur) > 0.5:
                err(f"곡 길이 불일치: release.json {declared}s vs 음원 {dur:.2f}s")
        else:
            err("WAV 없음 (유통사 요구 6번)")
        if mp3s:
            from mutagen.mp3 import MP3

            m = MP3(str(mp3s[0]))
            if m.info.bitrate < 320000:
                err(f"MP3 비트레이트 부족: {m.info.bitrate // 1000}kbps (320 필요)")
            else:
                ok(f"MP3 {m.info.bitrate // 1000}kbps")
        else:
            warn("MP3 없음")
    else:
        warn("out/audio/ 없음 — 마스터 수령 후 배치")

    # AI 사용여부 — 유통사 요구 항목. 값이 없으면 접수되지 않는다.
    if "aiUsed" not in rel.get("release", {}):
        err("release.aiUsed 없음 (트랙리스트 AI 사용여부 칸)")
    else:
        ok(f"AI 사용여부 {'Y' if rel['release']['aiUsed'] else 'N'}")

    # 8) 정산서류 — 최초 1회 제출분으로 갈음. 없어도 경고하지 않는다.
    settle_dir = base / "private"
    if settle_dir.exists() and any(settle_dir.iterdir()):
        ok("정산서류 있음(private/) — 이번 건은 첨부 불필요")

    # 9) 개인정보 누출
    for md in (base / "content").glob("*.md"):
        text = md.read_text(encoding="utf-8")
        if re.search(r"\d{3}-\d{2,3}-\d{6}", text) or re.search(r"\b110-\d{3}-\d{6}\b", text):
            err(f"계좌로 보이는 숫자가 본문에 있음: {md.name}")

    # 10) 유통 범위와 ISRC
    if "해외" in rel["release"].get("territory", ""):
        if any(t.get("isrc", "TODO") == "TODO" for t in rel["tracks"]):
            err("해외 유통인데 ISRC 미발급")

    print(f"== {slug} 점검")
    for m in oks:
        print("  [ok]  ", m)
    for m in warnings:
        print("  [warn]", m)
    for m in errors:
        print("  [ERR] ", m)
    print()
    if errors:
        print(f"제출 불가: 오류 {len(errors)}건")
        return 1
    print("제출 준비 완료" if not warnings else "제출 가능 (경고 확인)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
