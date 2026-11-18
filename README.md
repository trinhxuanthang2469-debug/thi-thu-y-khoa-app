# Thi Thử Y Khoa – ứng dụng Android

Ứng dụng luyện tập và thi thử cho kỳ kiểm tra đánh giá năng lực hành nghề (4 chức danh bác sĩ), đóng gói từ trang thithugphn.vn bằng Capacitor.

Khác với trang web:

- Không có mục Tin tức; chỉ có liên kết sang hoidongykhoaquocgia.vn.
- Đăng ký, đăng nhập bằng cùng tài khoản với trang web (máy chủ thithugphn.vn). Ứng dụng giữ phiên bằng token, không dùng cookie.
- Ngân hàng 2.879 câu nằm sẵn trong ứng dụng. Khi mất mạng vẫn làm bài được; kết quả được giữ trên máy và tự đồng bộ lên máy chủ khi có mạng lại.
- Người dùng tự xoá được tài khoản trong mục Thông tin tài khoản (Google Play yêu cầu).
- Quảng cáo banner AdMob ở đáy màn hình.

## Lấy tệp cài đặt

Mỗi lần đẩy mã lên nhánh `main`, GitHub tự dựng app (thẻ **Actions** → lượt chạy mới nhất → mục **Artifacts**):

| Tệp | Dùng để |
|---|---|
| `thi-thu-y-khoa-apk-thu` (app-debug.apk) | Cài thử trực tiếp trên điện thoại Android |
| `thi-thu-y-khoa-aab` (app-release.aab) | Tải lên Google Play (cần khai báo khoá ký, xem dưới) |

Cũng có thể bấm **Run workflow** trong thẻ Actions để dựng lại mà không cần đẩy mã.

## Việc phải làm trước khi phát hành lên Google Play

1. **Đổi ID quảng cáo thử sang ID thật** (lấy trong tài khoản AdMob):
   - `android/app/src/main/res/values/strings.xml`: `admob_app_id` (dạng `ca-app-pub-xxxx~yyyy`).
   - `src/ads.json`: `androidBanner` (dạng `ca-app-pub-xxxx/zzzz`) và đặt `"testing": false`.
   Bản hiện tại dùng ID thử của Google nên chỉ hiện quảng cáo mẫu, không tính tiền.
2. **Khai báo khoá ký** trong Settings → Secrets and variables → Actions của kho:
   `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.
   Chưa khai báo thì tệp AAB chưa được ký và Google Play sẽ không nhận.
3. **Chính sách quyền riêng tư**: https://thithugphn.vn/chinh-sach-ung-dung/ · **Địa chỉ hướng dẫn xoá tài khoản**: https://thithugphn.vn/chinh-sach-ung-dung/#xoa-tai-khoan
4. **Nội dung trang ứng dụng trên Google Play**: xem `store/listing.md`; biểu tượng 512×512 ở `store/icon-512.png`.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `www/` | Bản web của ứng dụng (đã dựng sẵn) |
| `src/native.js`, `src/ads.json` | Nút Back của Android và quảng cáo AdMob |
| `android/` | Dự án Android (Capacitor 8) |
| `.github/workflows/android.yml` | Quy trình dựng trên GitHub |
| `tools/` | Công cụ dựng `www/` và biểu tượng (chạy ở máy của người phát triển) |

Mã ứng dụng: `vn.thithugphn.app`. Yêu cầu Android 7.0 trở lên.

Kho này chứa toàn bộ ngân hàng câu hỏi kèm đáp án, nên để ở chế độ riêng tư.
