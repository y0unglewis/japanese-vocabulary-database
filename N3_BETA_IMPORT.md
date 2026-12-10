# Dùng Ocean & Ember N3 beta

Bản v0.2.0-beta.1 có 257 note với 257 thẻ Kanji mặc định. Tệp APKG và TSV dùng cùng note type và các template Ocean & Ember đã có trong v0.1.1. Ví dụ, nghĩa và ngữ cảnh của 50 note prototype được giữ nguyên.

## Nhập mới vào profile thử

1. Mở Anki Desktop và tạo profile riêng bằng **File → Switch Profile → Add**.
2. Chọn **File → Import** và mở `Ocean_Ember_N3_Beta.apkg`. APKG có sẵn deck, trường dữ liệu, template và nhãn ưu tiên. Deck giữ tên `JLPT N3 Ocean & Ember Prototype` để tương thích với v0.1.1.
3. Kiểm tra trong Browse thấy 257 note và 257 thẻ mặc định. Có thể bật Kana bằng `KanaOptIn` khi chữ viết khác cách đọc, hoặc bật Listening bằng `ListeningOptIn`. TTS dùng giọng Nhật cục bộ. Nghe thực tế trên Desktop là hạng mục Phase 6.

## Cập nhật profile có v0.1.1 và giữ lịch ôn

1. Tạo bản sao lưu collection trước khi import. Dùng **File → Create Backup** hoặc xuất bản sao lưu `.colpkg` có media bằng **File → Export**. Ghi lại ngày ôn và số thẻ để kiểm tra sau import.
2. Dùng **File → Import** với `Ocean_Ember_N3_Beta.tsv`. Chọn cập nhật note hiện có, giữ note type `Ocean & Ember N3 Prototype`, giữ ánh xạ cột GUID và bật HTML. Giữ các trường `KanaOptIn`, `LegacyKanaKeep` và `ListeningOptIn` ở trạng thái không ánh xạ. TSV cập nhật cũng để cột Tags ngoài ánh xạ để giữ nhãn riêng.
3. Kiểm tra lại lịch ôn của các thẻ cũ và 207 note được thêm. Cột Tags nằm trong TSV nguồn để dựng APKG, nên dùng đúng TSV cập nhật ở bước 2. Nhãn ưu tiên cho các note mới đi cùng APKG. TSV cập nhật giữ thứ tự nhập theo xếp hạng nhưng tôn trọng cách profile đang chọn thứ tự học thẻ mới.
4. Nếu cần quay lại trước lần import, dùng **File → Switch Profile** và chọn bản lưu tại mục mở backup, hoặc import bản `.colpkg` đã xuất. Chọn đúng bản trước khi cập nhật vì phục hồi sẽ bỏ các thay đổi sau mốc lưu.

T đã kiểm thử luồng trên bộ Anki backend 25.9.2 trong collection tạm biệt lập. Lần kiểm thử này xác nhận 50 GUID cũ, lịch ôn, FSRS, lịch sử ôn và nhãn riêng của các note đã đánh dấu. [Anki Backups](https://docs.ankiweb.net/manual/backups) · [Anki Text Files](https://docs.ankiweb.net/manual/importing/text-files)
