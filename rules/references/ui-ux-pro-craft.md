# Chuẩn thiết kế UX/UI Pro Craft

Áp dụng cho vai trò Frontend Lead khi thiết kế mới, đánh giá hoặc nâng cấp giao diện web và ứng dụng. Mục tiêu là tạo sản phẩm có chiều sâu thị giác, chuyển động tự nhiên và hiệu năng mượt, tránh hoàn toàn dấu ấn giao diện sinh tự động (AI slop). Khi repo sở hữu có Design System hoặc thư viện thành phần riêng, nâng cấp tại thành phần dùng chung thay vì viết lại rải rác.

## 1. Chọn chế độ mật độ (Adaptive Density)

Xác định đúng loại sản phẩm trước khi bố cục để không áp nhầm khoảng trống marketing vào phần mềm nghiệp vụ:

- **Chế độ App / Admin Ops (Dashboard, ERP, CRM, Tài chính)**: Ưu tiên hiệu suất thao tác, tầm nhìn dữ liệu và thứ bậc rõ. Dùng khung bố cục gọn (không bọc card lồng card hay double-padding cho Page Header), kết hợp lưới **Bento bất đối xứng** cho cụm KPI chính và bảng dữ liệu mật độ cao có `font-variant-numeric: tabular-nums`. Ưu tiên **Slide-Over Drawer** cho xem chi tiết hoặc chỉnh sửa nhanh thay vì bật modal chắn toàn màn hình.
- **Chế độ Editorial / Marketing (Landing page, Portfolio, Giới thiệu sản phẩm)**: Dùng khoảng thở rộng, tiêu đề có trọng lượng thị giác cao, bố cục bất đối xứng (split, bento lệch nhịp, z-axis nhẹ), giới hạn độ rộng đoạn văn khoảng 60–70 ký tự và `text-wrap: balance` cho tiêu đề.
- **Quy tắc co giãn Mobile**: Mọi bố cục bất đối xứng phải chuyển gọn về 1 cột dưới `768px`, bỏ xoay/lồng chồng gây kẹt vùng chạm, và luôn dùng `min-h-[100dvh]` thay vì `100vh` để tránh nhảy khung trên trình duyệt di động.

## 2. Hệ màu, Ánh sáng & Chống AI Slop

- **Kỷ luật màu sắc**: Chọn nền trung tính nhất quán một họ (tối sâu như obsidian/charcoal hoặc sáng ấm như alabaster/stone; không trộn xám ấm và xám lạnh, không dùng đen tuyệt đối `#000000` cho toàn trang). Giới hạn **1 màu accent chủ đạo** đã tiết chế độ bão hòa cho hành động chính; các màu ngữ nghĩa (xanh lá, vàng hổ phách, đỏ) chỉ dùng cho trạng thái thực tế của dữ liệu.
- **Cấm các dấu vân tay AI**:
  - Không dùng dải màu cầu vồng trên sidebar, tabs hay nút hành động trong bảng.
  - Không dùng gradient tím/xanh cyan phát sáng (`glow-*`, nút CTA gradient rực, chữ số KPI gradient) cho sản phẩm vận hành và tài chính.
  - Không dùng icon ngôi sao/lấp lánh (`Sparkles`) làm logo thương hiệu; không dùng emoji thay icon giao diện.
  - Không lặp cụm 3 thẻ đối xứng bằng chằn chặn có thanh viền màu trên đỉnh và icon xoay khi hover.
- **Ánh sáng thống nhất**: Mọi bóng đổ phải cùng một hướng nguồn sáng (ưu tiên nguồn sáng từ đỉnh) và nhuốm nhẹ tông nền thay vì đổ bóng đen gắt.

## 3. Chiều sâu bề mặt & Kiến trúc thành phần

Tránh hai thái cực: nền kính mờ phát sáng rối mắt hoặc giao diện phẳng lì thiếu sức sống.

- **Double-Bezel (Khung 2 lớp)**: Với các vùng chứa quan trọng (sidebar, cụm KPI, bảng chính, drawer), dùng lớp vỏ ngoài mảnh (nền mờ nhẹ + viền hairline + padding 4–6px) ôm lấy lõi trong có viền sáng đỉnh `inset 0 1px 0` và bo góc đồng tâm nhỏ hơn vỏ ngoài.
- **Kết cấu tinh tế**: Có thể bổ sung lớp film-grain cố định siêu nhẹ (`opacity: 0.02–0.03`, `pointer-events: none`) và ánh sáng nền cố định phía trên để bề mặt có chất liệu mà không gây nhiễu chữ.
- **Cursor Spotlight**: Trên các thẻ Bento/KPI ở desktop, ưu tiên hiệu ứng vùng sáng cực nhẹ bám theo con trỏ tại bề mặt/viền thẻ để tạo cảm giác phản hồi xúc giác.
- **Button-in-Button CTA**: Với nút hành động chính có icon mũi tên hoặc dấu cộng, đặt icon trong vòng tròn nhỏ lồng bên trong nút và cho dịch chuyển/xoay nhẹ khi hover, kết hợp phản hồi nhấn vật lý (`active:scale-[0.97]`).
- **Biểu tượng (Iconography)**: Dùng 100% SVG nét mảnh đồng bộ một độ dày nét (`1.5px`–`1.75px`) trên toàn hệ thống.

## 4. Chuyển động có vật lý (Motion Choreography)

- **Đường cong chuẩn**: Thay `linear` hoặc `ease-in-out` mặc định bằng đường cong giảm tốc tự nhiên như `cubic-bezier(0.32, 0.72, 0, 1)` hoặc `cubic-bezier(0.16, 1, 0.3, 1)` trong khoảng `180ms–450ms`.
- **Chuyển động có mục đích**:
  - **Sliding Pill**: Tab và công tắc chuyển chế độ nên có thanh nền trượt mượt thay vì đổi màu đột ngột.
  - **Staggered Entry**: Các thẻ KPI và dòng dữ liệu xuất hiện tuần tự với độ trễ ngắn (`35ms–60ms`) kết hợp dịch chuyển nhẹ theo trục Y và opacity.
  - **Biểu đồ & Số liệu**: Đường sparkline/cột có hiệu ứng vẽ vào mượt khi nạp kỳ mới; giữ tương tác tức thì, không kéo dài animation cản trở thao tác lặp.

## 5. Typography & Hiển thị dữ liệu

- **Phân cấp rõ ràng**: Dùng đủ 4 độ đậm (`400`, `500`, `600`, `700`), siết nhẹ `letter-spacing` cho tiêu đề lớn, dùng câu chữ tự nhiên (sentence case) thay vì viết hoa chữ cái đầu mọi từ hoặc in hoa toàn bộ nhãn phụ.
- **Dữ liệu định lượng**: Bắt buộc bật `font-variant-numeric: tabular-nums` cho mọi cột số, tiền tệ, phần trăm, ngày tháng; định dạng tiền tệ theo chuẩn locale thực tế của dự án và tránh dữ liệu mẫu tròn trĩnh giả tạo.

## 6. Cổng kiểm chứng hiệu năng & Khả năng tiếp cận

Trước khi bàn giao mọi thay đổi giao diện, kiểm tra đủ 4 nhóm:

- **Hiệu năng GPU & Core Web Vitals**: Chỉ animate `transform` và `opacity` (không animate `top`, `left`, `width`, `height`). Chỉ dùng `backdrop-blur` cho phần tử cố định (`fixed`/`sticky` như topbar, drawer, overlay) — không áp `backdrop-blur` nặng lên các khối nằm trong vùng cuộn. Giữ ngưỡng Core Web Vitals đạt chuẩn: `LCP <= 2.5s`, `INP <= 200ms`, `CLS < 0.1` (khai báo rõ kích thước ảnh/media để chống nhảy bố cục).
- **Đầy đủ trạng thái**: Mọi luồng dữ liệu phải có Skeleton khớp bố cục khi tải, Empty state có hướng dẫn hành động, Error state rõ ràng tại chỗ (không dùng `window.alert`/`confirm`) và phản hồi thành công gọn nhẹ.
- **Khả năng tiếp cận (WCAG 2.2 AA)**: Tương phản chữ tối thiểu `4.5:1`, kích thước vùng chạm/click tối thiểu `24x24 CSS px` (WCAG 2.5.8), phần tử đang focus không bị sticky header hay overlay che khuất (WCAG 2.4.11, dùng `scroll-padding-top` phù hợp), có vòng focus rõ khi điều hướng bàn phím, nhãn `aria-label` cho nút chỉ có icon và tôn trọng `@media (prefers-reduced-motion: reduce)`.
- **Đa kích thước màn hình**: Kiểm tra thực tế ở các mốc đại diện (`375px`, `768px`, `1024px`, `1440px`) bảo đảm không tràn ngang, không cắt chữ và giữ đúng vùng chạm trên di động.
