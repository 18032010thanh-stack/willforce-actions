# Quy trình GitHub cho AI

## Tạo tập

Dùng Git và GitHub CLI có quyền tạo nhánh và workflow trên đúng kho. Kiểm tra quyền trước khi đẩy, không ghi token vào repo. Nếu đã mở nhánh skill, dùng bản sao sạch hoặc worktree riêng. Ví dụ dưới đây dành cho EP04 v1, thay mọi tên nhánh và mã tập khi làm tập khác.

```bash
git clone --single-branch --branch skills/focus-series https://github.com/18032010thanh-stack/willforce-actions.git focus-work
cd focus-work
S=.agents/skills/focus-series
python3 "$S/scripts/series.py" check
git ls-remote --heads origin 'refs/heads/qa/ep*' 'refs/heads/render/ep*' 'refs/heads/video-ep*'
git switch -c qa/ep04-v1
python3 "$S/scripts/series.py" init EP04 v1
```

Script chỉ chuẩn bị tệp, không tự dựng, commit hoặc push. Không dùng tên nhánh đang có cho một bản xuất mới. Nếu v1 đã có video thì tạo v2 từ nhánh skill sạch rồi đưa các thay đổi sáng tạo cần giữ sang. Không chỉnh bản đã duyệt.

## Viết kế hoạch trước khi sửa mã

Làm theo [CAMERA.md](CAMERA.md). Điền từng dòng trong EPISODE.md do init tạo, giữ nhãn của mẫu. Dùng khung cục bộ từ 0 trong từng cảnh. Khi viết lại phiên bản, giữ ý đã duyệt và nêu điều cần sửa. Viết phần cuối thành các nhịp riêng.

```bash
python3 "$S/scripts/series.py" plan
```

Lệnh chỉ kiểm tra mẫu có đủ nội dung bắt buộc. Tự kiểm tra logic hé lộ, sau đó trình bày kế hoạch 5 cảnh và các nhịp kết cho chủ kênh trước khi viết mã. Nếu đã được giao làm luôn thì tiếp tục. Nếu được yêu cầu chờ duyệt, dừng ở kế hoạch.

## Dựng theo kế hoạch

- Thay 5 cảnh trong episode.py, giữ giao diện image(k,i), bounds, qa(), View, nhạc, tỷ lệ và nhịp chuyển cảnh. Tham khảo mã đã duyệt. Không thay đổi mã trong thư mục skill. Mọi lệnh gọi tạo hình hoặc video, kể cả ảnh thử, chỉ chạy trong GitHub Actions.
- Thêm kiểm tra chuyển động đúng hành động mới vào episode.py hoặc audit.py. Kiểm tra điểm chạm thật theo tọa độ, kích thước khớp, chân trụ, khung có vật thể xuyên nhau, vật lý và thời điểm phát lực. Chọn cả khung trước và sau cú hé lộ, lúc máy đi xa nhất và hình kết. Chọn lại 12 mốc mỗi cảnh trong times của audit.py, nhất là trước, đúng và sau va chạm. Cập nhật các chỉ số ảnh đại diện, bảng tư thế khi cần. Không dùng kết quả QA EP02 cho tập mới.
- Mã mẫu tự kiểm tra dấu vân tay SHA-256 của full.flac và hero.py. Khung chuẩn 1080 × 1920, bản xem QA 360 × 640, H.264 MP4. Không dùng workflow cũ của tập khác.

## QA trước khi xuất

```bash
git add EPISODE.md episode.py audit.py hero.py design.py scale.py focus.py rolling.py metal.py full.flac .github/workflows/series-qa.yml
git commit -m "EP04 v1 motion QA"
git push -u origin HEAD
SHA=$(git rev-parse HEAD)
gh run list --branch qa/ep04-v1 --commit "$SHA"
```

Đợi đúng lượt QA bằng gh run watch với ID và --exit-status. Nếu lỗi, đọc log, sửa, commit trên nhánh QA và đẩy lại. Khi thành công, lấy kết quả đã tạo trên GitHub bằng lệnh dưới đây. Việc đọc bản có sẵn không tạo video mới.

```bash
git fetch origin "motion-$SHA"
mkdir -p "../review-$SHA"
git archive FETCH_HEAD | tar -x -C "../review-$SHA"
```

Mở sequence-review.jpg, sequence-hero.jpg, sequence0.jpg đến sequence4.jpg. Xem motion.mp4 ở tốc độ thật, xem các điểm khó trên slow.mp4 (thời gian nhân 4). Kiểm tra hình và tiếng ở tốc độ thật. Nếu không mở được bằng chứng, báo rõ và chưa xuất. Đừng kết luận đạt chỉ dựa vào mã thoát của workflow.

- Đủ 1.014 khung, 5 cảnh, khớp nhạc, chữ đọc rõ, không có đoạn trống hay chuyển cảnh đột ngột.
- Không co giãn cơ thể, trượt chân, gãy khớp, đổi bên tay, che đầu, tay hụt đạo cụ hay nhảy vị trí. Xem kỹ khi camera đổi tỷ lệ.
- Mỗi cảnh có ý khác, dễ nhận ra hành động, camera chưa lộ kết quả quá sớm. Đủ thời gian cảm nhận cú kết.
- Áp dụng mục “Khi nào phải sửa” trong CAMERA.md, đối chiếu mỗi cảnh với kế hoạch, đặc biệt là đường máy và nhịp kết. Nếu chưa đạt, sửa rồi lặp lại trên SHA mới. Ghi ngắn gọn bằng chứng đã xem và kết quả thực tế cho người dùng. Nếu người dùng yêu cầu chờ duyệt thì dừng trước xuất.

## Đẩy lệnh xuất rồi dừng

Chỉ khi đủ bằng chứng và đã xem đạt, chạy từ đúng commit QA sạch. Tham số --reviewed xác nhận AI đã kiểm tra bằng mắt. Chương trình kiểm tra lại HEAD và nhánh bằng chứng. Bước GitHub kiểm tra commit cha cùng danh sách tệp thay đổi. Chỉ workflow xuất được phép khác đi.

```bash
git switch -c render/ep04-v1-540
python3 "$S/scripts/series.py" release EP04 v1 --reviewed "$SHA"
git add .github/workflows/series-export.yml
git commit -m "Export reviewed EP04 v1 at 540p"
git push -u origin HEAD
```

Gửi hai link mà script in ra rồi dừng ngay. Nêu rõ link tải chỉ mở sau khi thành công. Không chờ, không theo dõi tiếp, không tự lên 1080p. Nếu được yêu cầu Full HD, xuất từ đúng SHA QA đã duyệt trên nhánh mới đuôi -1080, thêm --size 1080.

Khi được hỏi kiểm tra, dùng gh run list và gh run view đối chiếu đúng nhánh, xác nhận file có trên nhánh video-ep04-v1-540 và link mở được. Chỉ gửi MP4 trực tiếp qua raw.githubusercontent.com. Không thay bằng ZIP hoặc link Cloud. Nếu lỗi, đọc log và khắc phục trong phạm vi đã được yêu cầu. Thay đổi nội dung phải QA lại.
