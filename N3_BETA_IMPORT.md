# Dùng Ocean & Ember N3 Beta.4

Bản v0.2.0-beta.4 có 2.324 note với 2.324 thẻ Kanji mặc định. APKG và TSV dùng note type và các template Ocean & Ember từ v0.1.1. Bản cập nhật giữ GUID và toàn bộ nội dung của 2.035 note Beta.3.

## Nhập mới vào profile thử

1. Mở Anki Desktop và tạo profile riêng bằng **File → Switch Profile → Add**.
2. Chọn **File → Import** và mở `Ocean_Ember_N3_Beta.4.apkg`. APKG có sẵn deck, trường dữ liệu, template và nhãn ưu tiên. Deck giữ tên `JLPT N3 Ocean & Ember Prototype` để tương thích với v0.1.1.
3. Kiểm tra trong Browse thấy 2.324 note và 2.324 thẻ mặc định. Có thể bật Kana bằng `KanaOptIn` khi chữ viết khác cách đọc, hoặc bật Listening bằng `ListeningOptIn`. TTS dùng giọng Nhật cục bộ. Nghe thực tế trên Desktop là hạng mục Phase 6.

## Cập nhật profile từ v0.1.1, Beta.1, Beta.2 hoặc Beta.3

1. Tạo bản sao lưu collection trước khi import. Dùng **File → Create Backup** hoặc xuất bản sao lưu `.colpkg` có media bằng **File → Export**. Ghi lại ngày ôn và số thẻ để kiểm tra sau import.
2. Dùng **File → Import** với `Ocean_Ember_N3_Beta.4.tsv` đi kèm, hoặc `anki/Ocean_Ember_N3_Beta.tsv` trong ZIP Beta.4. Chọn cập nhật note hiện có, giữ note type `Ocean & Ember N3 Prototype`, giữ ánh xạ cột GUID và bật HTML. Giữ các trường `KanaOptIn`, `LegacyKanaKeep` và `ListeningOptIn` ở trạng thái không ánh xạ. Tệp cập nhật để trống ánh xạ Tags nhằm giữ nhãn riêng.
3. Kiểm tra lịch ôn của các thẻ cũ. Với đủ 2.035 note Beta.3, lượt nhập thêm 289 note. Các lượt nhập từ đủ Beta.2, Beta.1 và v0.1.1 lần lượt thêm 1.109, 2.067 và 2.274 note. TSV xếp note mới theo thứ tự ưu tiên trong tệp. Thứ tự học thẻ mới còn phụ thuộc cài đặt của profile.
4. Nếu cần quay lại trước lần import, dùng **File → Switch Profile** và chọn bản lưu tại mục mở backup, hoặc import bản `.colpkg` đã xuất. Chọn đúng bản trước khi cập nhật vì phục hồi sẽ bỏ các thay đổi sau mốc lưu.

## Thêm nhãn dự án sau khi cập nhật TSV

Các note mới từ TSV bắt đầu với Tags trống. Có thể để như vậy hoặc dùng lệnh tùy chọn bên dưới từ thư mục repo sau khi cài `anki==25.9.2`. Dùng `anki/Ocean_Ember_N3_Beta_Fresh.tsv` từ ZIP đã kiểm checksum làm danh sách nhãn cho lệnh. Đóng Anki Desktop và thử trên một bản sao lưu `.anki2` trước.

```sh
python -m scripts.n3_beta_tags /path/to/collection.anki2 /path/to/anki/Ocean_Ember_N3_Beta_Fresh.tsv
python -m scripts.n3_beta_tags /path/to/collection.anki2 /path/to/anki/Ocean_Ember_N3_Beta_Fresh.tsv --apply
```

Lệnh đầu chỉ xem trước. Sau khi kiểm tra số GUID khớp và các mục `missing_guids`, `mismatched_guids`, `priority_conflicts`, có thể chạy lệnh thứ hai để áp dụng. Công cụ đối chiếu note type, GUID, từ viết và cách đọc rồi chỉ thêm `JLPT::N3`, `Review::AIReviewed`, `Priority::P3` hoặc `Priority::P4` khi phù hợp. Nhãn đã có được giữ. Nếu một note đã có nhãn `Priority::` khác, công cụ giữ nhãn đó và báo xung đột để người học tự xem lại.

Cả bốn đường nâng cấp đã qua kiểm thử trên Anki backend 25.9.2 trong collection tạm. Hai lần nhập liên tiếp giữ GUID, lịch ôn, FSRS, lịch sử ôn, nhãn riêng và tùy chọn Kana/Listening. [Kết quả kiểm thử](reports/coverage/phase-4-n3-beta4-backend-qa.json) · [Anki Backups](https://docs.ankiweb.net/manual/backups) · [Anki Text Files](https://docs.ankiweb.net/manual/importing/text-files)
