# music-dist

음원 유통사(바른음원협동조합)에 제출할 서류 묶음을 아티스트별로 만드는 저장소.

https://github.com/hwangtab/music-dist (public)

한 아티스트 = `artists/<slug>/` 한 폴더. 문서는 전부 `release.json`에서 생성한다.
지침 정본은 [CLAUDE.md](CLAUDE.md).

## 구조

```
artists/<slug>/
  release.json       정본 데이터(아티스트·앨범·크레딧·일정)
  lyrics/en.txt      가사 원문(부른 그대로)
  lyrics/ko.txt      국문 해석(참고용)
  content/*.md       아티스트·앨범·보도자료 원고
  assets/cover.jpg   앨범 커버(긴 변 1448px 이상)
  assets/artist.jpg  아티스트 대표사진
  private/           신분증·통장 (커밋 금지)
  out/               생성물
templates/           유통사 원본 양식(docx, xlsx)
scripts/             build / check / pack / preview / render_png
docs/                ISRC 절차, 정산, 체크리스트, 리서치 원칙
```

## 사용

```bash
python scripts/build.py k-another-me        # out/ 에 문서 5종 생성
python scripts/check.py k-another-me        # TODO·해상도·ISRC 형식 검사
python scripts/preview.py <file.docx> ...   # Word/Excel COM으로 PDF 변환
python scripts/render_png.py "03*"          # PDF를 PNG로 (눈으로 확인용)
python scripts/pack.py k-another-me         # 유통사 제출용 zip
```

## 새 아티스트 추가

1. `artists/<slug>/` 를 복사해 `release.json`을 고친다.
2. 가사·원고·이미지를 채운다.
3. `build` → `check` → `pack`.

## 필요한 패키지

`python-docx`, `openpyxl`, `Pillow`, `pywin32`(미리보기), `pymupdf`(PDF 확인).
