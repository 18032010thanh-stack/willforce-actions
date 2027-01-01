---
name: focus-series
description: "Làm tiếp EP03 trở đi cho series hoạt hình người que truyền động lực, giữ mẫu Focus Hero và nhạc EP02 đã duyệt. Dùng khi lên ý tưởng, dựng, QA, xuất hoặc kiểm tra video của series này."
---

# Focus Series

Đây là hướng dẫn thực hiện cho AI trong cả cuộc trò chuyện mới, không yêu cầu nhớ các lượt trước. Trả lời người dùng bằng tiếng Việt. Nếu chỉ được cung cấp đường dẫn đến tệp này, lấy trọn thư mục skill và các tài liệu liên quan từ GitHub.

Kho chính thức là [18032010thanh-stack/willforce-actions](https://github.com/18032010thanh-stack/willforce-actions/tree/skills/focus-series), nhánh `skills/focus-series`, thư mục `.agents/skills/focus-series`. Dùng bản này làm điểm xuất phát trong thư mục làm việc mới. Không thay thế dự án bằng What If Kit.

## Khi bắt đầu

1. Đọc [quy tắc](references/RULES.md), [quy trình](references/PRODUCTION.md) và [sổ tập](references/EPISODES.md). Đối chiếu nhánh mới hơn và lời duyệt của chủ kênh. Bản xuất thành công chưa đồng nghĩa với bản được duyệt.
2. Xem [EP02 đã duyệt](assets/approved/EP02-540.mp4), [8 tư thế](assets/approved/sequence-hero.jpg) và [bảng 5 cảnh](assets/approved/sequence-review.jpg). Xem [EP01](assets/approved/EP01.mp4) để hiểu cách đối chiếu, không sao chép lại tình huống. Nếu chỉ xem được ảnh, nói rõ mức đã xem.
3. Nếu người dùng chỉ hỏi, yêu cầu đề xuất, kiểm điểm hoặc nói “chưa làm”, trả lời đúng phạm vi rồi dừng. Nếu yêu cầu làm luôn, tự chọn 5 ý mới khi chưa có kịch bản. Giữ các chi tiết đã chốt. Không hỏi lại thông số có sẵn.
4. Nếu làm tập mới, chạy `python3 .agents/skills/focus-series/scripts/series.py check` tại gốc bản sao kho. Dùng script và trình tự trong PRODUCTION. Tạo nhánh riêng. Không chỉnh tài liệu gốc hay xuất bản thử chỉ để cài skill.
5. Chỉ GitHub Actions được tạo khung hình QA và video. Xem và sửa đến khi đạt QA. Đẩy lệnh xuất xong, gửi link theo dõi và link MP4 dự kiến rồi **dừng ngay**. Khi được hỏi kiểm tra, xác minh đúng tập, phiên bản và file trước khi gửi. Nếu chỉ yêu cầu link, chỉ gửi link tải GitHub trực tiếp, không ZIP.

Nếu gặp mâu thuẫn, làm theo yêu cầu hiện tại của chủ kênh trong phạm vi được phép. Không tự nâng cấp mẫu chuẩn sau một lần thử. Không gửi tài liệu hay mã riêng tư khác vào kho công khai.
