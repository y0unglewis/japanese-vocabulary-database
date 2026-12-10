# Dùng Ocean & Ember N3 Beta.2

Bản v0.2.0-beta.2 có 1.215 note với 1.215 thẻ Kanji mặc định. APKG và TSV dùng cùng note type và các template Ocean & Ember đã có trong v0.1.1. Ví dụ, nghĩa và ngữ cảnh của cả 257 note Beta.1 được giữ nguyên.

## Nhập mới vào profile thử

1. Mở Anki Desktop và tạo profile riêng bằng **File → Switch Profile → Add**.
2. Chọn **File → Import** và mở `Ocean_Ember_N3_Beta.2.apkg`. APKG có sẵn deck, trường dữ liệu, template và nhãn ưu tiên. Deck giữ tên `JLPT N3 Ocean & Ember Prototype` để tương thích với v0.1.1.
3. Kiểm tra trong Browse thấy 1.215 note và 1.215 thẻ mặc định. Có thể bật Kana bằng `KanaOptIn` khi chữ viết khác cách đọc, hoặc bật Listening bằng `ListeningOptIn`. TTS dùng giọng Nhật cục bộ. Nghe thực tế trên Desktop là hạng mục Phase 6.

## Cập nhật profile từ v0.1.1 hoặc Beta.1

1. Tạo bản sao lưu collection trước khi import. Dùng **File → Create Backup** hoặc xuất bản sao lưu `.colpkg` có media bằng **File → Export**. Ghi lại ngày ôn và số thẻ để kiểm tra sau import.
2. Dùng **File → Import** với `Ocean_Ember_N3_Beta.2.tsv` đi kèm, hoặc `anki/Ocean_Ember_N3_Beta.tsv` trong ZIP Beta.2. Chọn cập nhật note hiện có, giữ note type `Ocean & Ember N3 Prototype`, giữ ánh xạ cột GUID và bật HTML. Giữ các trường `KanaOptIn`, `LegacyKanaKeep` và `ListeningOptIn` ở trạng thái không ánh xạ. Tệp cập nhật để trống ánh xạ Tags nhằm giữ nhãn riêng.
3. Kiểm tra lại lịch ôn của các thẻ cũ. Nếu profile có đầy đủ 50 note v0.1.1, lượt nhập thêm 1.165 note. Từ đủ 257 note Beta.1, lượt nhập thêm 958 note. TSV sắp note mới theo xếp hạng trong tệp. Thứ tự học thẻ mới còn phụ thuộc cài đặt của profile.
4. Nếu cần quay lại trước lần import, dùng **File → Switch Profile** và chọn bản lưu tại mục mở backup, hoặc import bản `.colpkg` đã xuất. Chọn đúng bản trước khi cập nhật vì phục hồi sẽ bỏ các thay đổi sau mốc lưu.

## Thêm nhãn dự án sau khi cập nhật TSV

Các note mới từ TSV bắt đầu với Tags trống. Có thể để như vậy hoặc dùng lệnh tùy chọn bên dưới từ thư mục repo sau khi cài `anki==25.9.2`. Dùng `anki/Ocean_Ember_N3_Beta_Fresh.tsv` từ ZIP đã kiểm checksum làm danh sách nhãn cho lệnh. Đóng Anki Desktop và thử trên một bản sao lưu `.anki2` trước.

```sh
python -m scripts.n3_beta_tags /path/to/collection.anki2 /path/to/anki/Ocean_Ember_N3_Beta_Fresh.tsv
python -m scripts.n3_beta_tags /path/to/collection.anki2 /path/to/anki/Ocean_Ember_N3_Beta_Fresh.tsv --apply
```

Lệnh đầu chỉ xem trước. Sau khi kiểm tra số GUID khớp và các mục `missing_guids`, `mismatched_guids`, `priority_conflicts`, có thể chạy lệnh thứ hai để áp dụng. Công cụ đối chiếu note type, GUID, từ viết và cách đọc rồi chỉ thêm `JLPT::N3`, `Review::AIReviewed`, `Priority::P3` hoặc `Priority::P4` khi phù hợp. Nhãn đã có được giữ. Nếu một note đã có nhãn `Priority::` khác, công cụ giữ nhãn đó và báo xung đột để người học tự xem lại.

Cả hai đường nâng cấp đã qua kiểm thử trên Anki backend 25.9.2 trong collection tạm. Hai lần nhập liên tiếp giữ GUID, lịch ôn, FSRS, lịch sử ôn, nhãn riêng và tùy chọn Kana/Listening. [Kết quả kiểm thử](reports/coverage/phase-4-n3-beta2-backend-qa.json) · [Anki Backups](https://docs.ankiweb.net/manual/backups) · [Anki Text Files](https://docs.ankiweb.net/manual/importing/text-files)
