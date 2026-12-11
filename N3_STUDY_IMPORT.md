# Ocean & Ember N3 · Bản học theo bài

Bộ dùng để học có 2.324 note và 2.324 thẻ mặc định từ Beta.4. Mỗi nghĩa giữ GUID, nội dung Nhật–Anh–Việt, ví dụ, ngữ cảnh và note type `Ocean & Ember N3 Prototype`.

## Nhập mới và học theo bài

1. Tạo profile thử trong Anki Desktop bằng **File → Switch Profile → Add**.
2. Chọn **File → Import**. Dùng `Ocean_Ember_N3_Study.apkg` để lấy toàn bộ N3 hoặc chọn tệp `.apkg` trong `units/` để học một bài. Mở `N3_STUDY_UNITS.json` để tra thứ tự, chủ đề và số thẻ của từng tệp.
3. Mở **日本語 → JLPT N3 → 語彙 Vocabulary**. Học các bài Irodori 01–18 rồi chọn các bài tự học bổ sung theo thứ tự trong manifest. Trong mỗi bài, vị trí thẻ mới giữ thứ tự P3 → P4 → chưa xếp hạng và thứ tự tần suất đã có ở Beta.4. Để học cả bộ theo thứ tự này, dùng **New Card Gather Order → Deck** và **New Card Sort Order → Card type, then order gathered** trong tùy chọn deck cha. Có thể mở riêng một deck con để học độc lập.
4. Để thêm bộ đầy đủ sau bộ lẻ hoặc nhập lại APKG, đặt **Update notes → Never**, **Update note types → Never** và giữ **Import any learning progress** ở trạng thái tắt. Các GUID đã có giữ thẻ, tùy chọn cá nhân và deck đang dùng. Các GUID còn thiếu được thêm vào bài tương ứng. Anki có thể dùng tên hơi khác tùy phiên bản. [Anki Manual – Packaged Decks](https://docs.ankiweb.net/manual/importing/packaged-decks) · [Anki Manual – Deck Options](https://docs.ankiweb.net/manual/deck-options)

Mặc định mỗi note có một thẻ nhận mặt chữ. Có thể bật `KanaOptIn` khi cách viết khác cách đọc, hoặc `ListeningOptIn` để thêm thẻ nghe. Template dùng TTS tiếng Nhật của Anki. Kiểm thử phát âm thanh trên Desktop và thẩm định ngôn ngữ bởi người vẫn thuộc Phase 6.

## Cập nhật profile đã học

Sao lưu profile trước khi cập nhật. Dùng **File → Import** với `Ocean_Ember_N3_Study_Update.tsv`. Tệp này giống từng byte với TSV Beta.4. Chọn cập nhật note hiện có, nhận diện bằng cột GUID và note type `Ocean & Ember N3 Prototype`. Bật HTML. Để Tags, KanaOptIn, LegacyKanaKeep và ListeningOptIn ở trạng thái không ánh xạ.

Thẻ hiện có giữ nguyên deck và lịch ôn. Thẻ còn thiếu nhập từ TSV vào `JLPT N3 Ocean & Ember Prototype`. Nếu đang dùng deck cũ, TSV là đường cập nhật đã kiểm thử. Nếu nhập APKG bản học vào profile đó với tùy chọn **Never**, bản ghi trùng GUID giữ deck cũ. Có thể thử phân bài trong một profile riêng. [Hướng dẫn nhập TSV của Anki](https://docs.ankiweb.net/manual/importing/text-files)

Tuỳ chọn thêm nhãn dự án dùng `anki/Ocean_Ember_N3_Beta_Fresh.tsv` trong ZIP. Chạy lệnh xem trước trên bản sao collection đã đóng Anki Desktop. Công cụ giữ nhãn riêng và báo xung đột ưu tiên. Thêm `--apply` sau khi kiểm tra kết quả xem trước. [Quy trình nhãn Beta.4](https://github.com/y0unglewis/japanese-vocabulary-database/blob/b87ecdb489856a686f877552ed8e10414b3411e8/N3_BETA_IMPORT.md)

```sh
python -m scripts.n3_beta_tags /path/to/collection.anki2 anki/Ocean_Ember_N3_Beta_Fresh.tsv
```

## Giáo trình và phạm vi

Phần đầu có 230 note ở 18 bài bổ trợ giáo trình *Irodori: Japanese for Life in Japan — Pre-Intermediate (A2/B1)* của The Japan Foundation, bản trực tuyến tháng 3/2026, danh sách từ công bố ngày 29/10/2026. Mỗi thẻ trong nhóm này có đối chiếu mặt chữ, cách đọc và nghĩa với một trang của danh sách từ. Mỗi nghĩa có một bài chính khi có nhiều lần xuất hiện phù hợp. Tiêu đề tiếng Việt tóm tắt chủ đề từng bài, còn manifest ghi số bài và liên kết PDF chính thức. Đối chiếu bảo thủ nên tập thẻ chỉ bao phủ phần giao đã xác minh với Beta.4. [Giáo trình và các bài](https://www.irodori.jpf.go.jp/en/pre-intermediate/pdf.html) · [Danh sách từ](https://www.irodori.jpf.go.jp/assets/data/wordlist_ZZ.pdf)

Điều khoản của The Japan Foundation cho phép cung cấp miễn phí học liệu tự soạn có liên quan và ghi nguồn. Tệp phân bài chỉ thêm ID, số bài, trang tra cứu và tiêu đề chủ đề do dự án viết. Nội dung, bản dịch và ví dụ trên thẻ lấy từ Beta.4. 24 bài bổ sung có nhãn **自習ユニット Self-study** và chứa 2.094 note theo chủ đề từ vựng. Các bài Irodori phục vụ việc học theo chủ đề và CEFR A2/B1. Nhãn JLPT N3 đến từ staging của dự án. Số lần xuất hiện trong đề chính thức và đề mẫu còn ở trạng thái chưa biết. [Điều khoản sử dụng Irodori](https://www.irodori.jpf.go.jp/en/privacy.html)

## Kiểm tra và tái tạo

Dùng `SHA256SUMS.txt` để kiểm tra các tệp bàn giao tải riêng, và `FILE_MANIFEST.json` trong ZIP để kiểm tra đủ từng thành viên. `N3_STUDY_SENSE_UNITS.tsv` nối sense ID và GUID với bài, vị trí và trang nguồn. Kết quả kiểm thử import nằm trong `N3_STUDY_BACKEND_QA.json`. Các tệp trong `checkpoint/` giữ registry, tập đã nhận và hàng chờ bằng chứng nguyên gốc. Các đường dẫn trong checkpoint trỏ tới cấu trúc của ZIP Beta.4 đã khóa.

Từ thư mục repo, cài `anki==25.9.2` trong môi trường Python 3.11+. Dùng đúng ZIP và APKG Beta.4 được ghi trong manifest. Lệnh kiểm checksum của đầu vào, đọc bảng phân bài đã khóa và tự chạy QA ở collection tạm trước khi tạo ZIP. Khi dựng lại, so sánh manifest về thứ tự, nội dung nhập và kiểm thử backend. SHA-256 xác minh từng gói đã tạo vì byte APKG có thể khác theo metadata lúc xuất.

```sh
python -m scripts.build_n3_study \
  --beta-zip /path/to/JLPT_Phase_4_N3_v0.2.0-beta.4.zip \
  --beta-apkg /path/to/Ocean_Ember_N3_Beta.4.apkg \
  --output /path/to/n3-study-delivery
```

Phạm vi bản học là các nghĩa đã qua rà soát AI. Thông tin nguồn và công việc còn lại có trong [báo cáo staging](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4).
