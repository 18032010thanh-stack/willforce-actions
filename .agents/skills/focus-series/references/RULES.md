# Quy tắc của chủ kênh và chuẩn EP02

## Hình ảnh và chuyển động

- Video 2D dọc 9:16, dựng 100% bằng code. Giữ nền đen, người que trắng xám, bố cục thoáng, nét tròn. Nâng cấp bằng tỷ lệ, tạo hình, độ rõ, lực và diễn xuất. Không làm sặc sỡ. Chỉ nhấn màu khi mang thông tin, như lá xanh, nước xanh lam, hoa vàng, bóng cam hoặc đèn thành phố.
- Dùng đúng [hero.py](../assets/approved/hero.py) cho mọi người. Mẫu là nhân vật FOCUS phía phải cảnh 1 video người dùng gửi, đã được vẽ lại và duyệt ở EP02. Đầu tròn trắng không mặt, không băng đô, có khe nhỏ với vai, tay chân xa xám, tay chân gần trắng, bàn chân bo tròn. Giữ cả khi ngồi, lật hướng, tạo bóng và thu camera. Điều khiển bằng tư thế và góc khớp. Chủ kênh đã rút yêu cầu tạo IK mới. Các hàm IK đời trước trong thư viện phụ thuộc không phải mẫu nhân vật hiện tại.
- Trong episode.py, dùng hero.stance, hero.seated, hero.boxer, hero.shooter, hero.push hoặc viết hàm tư thế mới từ hero.Hero và hero.arm. Đặt origin ở sàn, scale đồng đều, facing bằng 1 hoặc -1. Gọi paint rồi neo đạo cụ theo hand hoặc world. Giữ hero.py nguyên vẹn. Thân dài 89 đơn vị, đầu bán kính 24, cách vai 43,5 tính từ tâm, mỗi đoạn tay 54. Giữ tỷ lệ ấy trong mọi góc máy.
- Ưu tiên người đứng hoặc ngồi yên tại chỗ. Thể hiện lực bằng lấy đà, vai, hông, cổ tay, va chạm, trả lực. Tránh cảnh chạy, leo, nhảy dài hoặc di chuyển khiến dáng méo. Cho vật thể và camera kể chuyện. Có thể dùng cảnh không có người. Đào đất là ví dụ về động tác đơn giản, không phải đề bài.
- Vật lăn phải quay đúng quãng đường chia bán kính. Dây căng đúng điểm neo. Vật cùng loại cùng hình và tỷ lệ, ví dụ vàng và bạc dùng chung hình khối. Domino phải chạm nhau rồi mới đổ, công tắc hạ rồi mới sáng. Áp dụng nguyên tắc tương ứng cho đạo cụ mới.

## Kể chuyện

Bắt buộc viết kế hoạch theo [CAMERA.md](CAMERA.md) trước khi dựng. Mỗi cảnh có hai lớp nghĩa. Khán giả thấy hành động trước, rồi hiểu lại hành động khi góc nhìn thay đổi. Quy mô phải có mốc so sánh và tác dụng cảm xúc. Dành cú hé lộ mạnh nhất cho cảnh 5. Khi kiểm tra, đối chiếu cả hình ảnh và thời điểm hé lộ với kế hoạch.

Mỗi tập có 5 ẩn dụ khác nhau về động lực, tập trung, kỷ luật, kiên trì hoặc lựa chọn. Phải hiểu được khi tắt tiếng. Bắt đầu nhanh, tránh khoảng chờ thừa. Mỗi cảnh có hành động, kết quả, điều người xem nhận ra. Dùng tương phản như EP01 và cú hé lộ như EP02. Cài dấu hiệu sớm, che thông tin có chủ đích, dùng camera lùi, đổi lớp sâu, ánh sáng, hạt bụi hoặc nhấn một hai khung va chạm khi có ích. Giữ đủ lâu để đọc kết quả. Cảnh cuối có sức nặng nhất. Không lặp lại cùng một việc năm lần hay thay tên rồi xuất lại EP02.

Chữ trong video bằng tiếng Anh ngắn, dễ đọc, chừa vùng giao diện Shorts. Không để đạo cụ hay nhân vật che chữ. Khi được yêu cầu chuẩn bị đăng, viết tiêu đề có EP và #Shorts, mô tả, hashtag, chữ thumbnail và bình luận ghim bằng tiếng Anh. Không tự đăng.

## Nhạc và thông số

Dùng đúng full.flac đã lưu từ nguồn người dùng. Không đổi bài, cắt, lặp, đổi tốc độ, thêm giọng, nhạc hay hiệu ứng âm thanh. Giữ 33,8 giây, 30 fps, 1.014 khung. Mã xuất giữ AAC 256 kbps của quy trình đã duyệt, có chuyển mã từ FLAC. Mốc tính từ 0, cận phải không thuộc cảnh.

| Cảnh | Khung | Số khung | Giây |
|---|---|---:|---:|
| 1 | 0–202 | 203 | 0–6,767 |
| 2 | 203–399 | 197 | 6,767–13,333 |
| 3 | 400–608 | 209 | 13,333–20,300 |
| 4 | 609–779 | 171 | 20,300–26,000 |
| 5 | 780–1013 | 234 | 26,000–33,800 |

QA nội bộ 360p như EP02. Bản thử gửi chủ kênh chỉ 540 × 960. Full HD 1080 × 1920 chỉ khi chủ kênh yêu cầu. Không render trên Cloud, máy cục bộ hay dịch vụ khác. Chỉ dùng GitHub Actions. Không gửi ZIP.
