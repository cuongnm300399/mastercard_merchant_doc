# GIẢI PHÁP CHO ĐƠN VỊ CHẤP NHẬN THANH TOÁN (MERCHANT SOLUTIONS) - BẢN DÀNH CHO KỸ SƯ LẬP TRÌNH
## Hệ thống quản lý thanh toán cho đơn vị chấp nhận thanh toán (Merchant Payment Management System, MPMS), Dịch vụ cổng thanh toán Mastercard (Mastercard Payment Gateway Services, MPGS), hệ thống thu soát vé tự động (Automated Fare Collection, AFC) và thanh toán vòng mở (open-loop) cho xe buýt/tàu điện đô thị (bus/metro)

> **Nguồn đối chiếu:** `Merchant solutions.pdf` - 195 trang.
>
> **Quy ước số trang:** `PDF tr. x` là trang vật lý trong tệp PDF; số này trùng với số in trên từng trang, từ 1 đến 195. Khoảng `x-y` bao gồm cả hai đầu.
>
> **Đối tượng đọc:** lập trình viên phía máy chủ (backend), phía giao diện (frontend), ứng dụng di động (mobile), kiến trúc sư giải pháp (solution architect), kỹ sư đảm bảo chất lượng (Quality Assurance, QA), kỹ sư phát triển và vận hành (Development and Operations, DevOps), và kỹ sư tích hợp thanh toán.
> **Mục tiêu:** đọc xong có thể hiểu hệ thống làm gì, dữ liệu đi qua đâu, các phân hệ (module) phối hợp thế nào, và cần lập trình/kiểm thử (code/test) những gì.

---

## Quy ước của tài liệu này

Tài liệu gốc là một **khái niệm giải pháp (solution concept), bản thiết kế chức năng (functional blueprint) và sổ tay luồng của tổ chức thẻ (card-scheme flow handbook)**; chưa phải tài liệu yêu cầu nghiệp vụ (Business Requirements Document - BRD), đặc tả yêu cầu phần mềm (Software Requirements Specification - SRS) hoặc đặc tả giao diện lập trình ứng dụng (Application Programming Interface specification - API specification) hoàn chỉnh. Tài liệu này dùng bốn nhãn:

- **[Theo PDF, tr. x]**: nội dung có trực tiếp tại trang được dẫn trong tài liệu gốc.
- **[Diễn giải]**: viết lại bằng ngôn ngữ kỹ thuật dễ hiểu nhưng không thay đổi ý nghĩa nguồn.
- **[Đề xuất kỹ thuật]**: thiết kế bổ sung để biến khái niệm (concept) thành hệ thống chạy được; cần khách hàng, tổ chức thanh toán (acquirer) và tổ chức thẻ (card scheme) phê duyệt trước khi đưa lên môi trường sản xuất (production).
- **[Cần xác nhận]**: tài liệu gốc thiếu định nghĩa, tự mâu thuẫn hoặc có dấu hiệu sao chép nhầm; không được dùng làm yêu cầu triển khai chính thức.

> Trong văn xuôi và nhãn sơ đồ, tài liệu ưu tiên mẫu **tiếng Việt (thuật ngữ tiếng Anh, chữ viết tắt)**. Sau lần giải nghĩa đầu tiên, chữ viết tắt có thể được dùng lại để tránh câu quá dài.
>
> Các đối tượng ký pháp đối tượng JavaScript (JavaScript Object Notation, JSON), đường dẫn giao diện lập trình ứng dụng (Application Programming Interface, API), lược đồ cơ sở dữ liệu (database schema), mã trạng thái (state code), mã sự kiện và tên trường trong khối mã là **định danh kỹ thuật mẫu nên được giữ nguyên**, không phải hợp đồng tích hợp (contract) chính thức của MPGS/NAPAS. Khi tích hợp phải dùng đúng phiên bản API, quy định của tổ chức thẻ (scheme mandate) và tài liệu do tổ chức thanh toán (acquirer) cung cấp.

---

# 0. Cách học nhanh

## 0.1. Lộ trình 3 vòng

### Vòng 1 - Hiểu bức tranh lớn

Đọc các chương 1, 2, 3, 5 và 12. Sau vòng này bạn phải trả lời được:

- Đơn vị chấp nhận thanh toán (Merchant), tổ chức thanh toán (Acquirer), ngân hàng phát hành (Issuer) và chủ thẻ (Cardholder) là ai?
- MPMS đứng ở đâu?
- Chạm vào/chạm ra (tap-in/tap-out) khác thanh toán bán lẻ thế nào?
- Vì sao cần gom giao dịch/chuyến đi (aggregation), danh sách chặn (deny list) và thu hồi nợ (debt recovery)?

### Vòng 2 - Hiểu luồng chạy thật

Đọc các chương 6 đến 18. Sau vòng này bạn phải mô tả được:

- Yêu cầu (request) đi qua phân hệ (module) nào trước/sau?
- Khi cấp phép giao dịch (authorization) quá thời gian chờ (timeout) thì làm gì?
- Khi chạm vào (tap-in) thành công nhưng cuối ngày không thu được tiền thì tạo trạng thái (state) nào?
- Thiết bị đầu cuối (terminal) mất mạng vẫn mở cổng theo quy tắc (rule) nào?

### Vòng 3 - Chuẩn bị mã nguồn (code)

Đọc các chương 19 đến 31. Sau vòng này bạn có thể:

- Chia ngữ cảnh giới hạn/phân hệ (bounded context/module);
- Thiết kế thực thể (entity), máy trạng thái (state machine), giao diện lập trình ứng dụng (API) và sự kiện (event);
- Lập kế hoạch kiểm thử (test plan);
- Tách môi trường dữ liệu chủ thẻ (Cardholder Data Environment - CDE) theo tiêu chuẩn bảo mật dữ liệu ngành thẻ (Payment Card Industry Data Security Standard - PCI DSS) khỏi phần còn lại;
- Ước lượng danh sách công việc (backlog) cho sản phẩm khả dụng tối thiểu (Minimum Viable Product, MVP).

## 0.2. Cách đọc sơ đồ Mermaid

- Mũi tên `A --> B`: A gọi hoặc đẩy dữ liệu sang B.
- Mũi tên hai chiều `<-->`: hai hệ thống trao đổi yêu cầu/phản hồi (request/response) hoặc đồng bộ hai chiều.
- Sơ đồ tuần tự (`sequenceDiagram`): đọc từ trên xuống theo thời gian.
- Sơ đồ trạng thái (`stateDiagram-v2`): đọc như vòng đời của một đối tượng (object).
- Sơ đồ luồng (`flowchart`): đọc như luồng quyết định hoặc kiến trúc.

## 0.3. Các điểm không nhất quán ngay trong PDF gốc

Các điểm dưới đây là lỗi hoặc chỗ mơ hồ của **nguồn**, không phải kết luận nghiệp vụ. Đội phát triển phải yêu cầu Mastercard, Visa và tổ chức thanh toán (acquirer) xác nhận trước khi biến thành quy tắc chạy thật:

| Trang PDF | Điểm cần xác nhận |
|---:|---|
| 1, 6, 10 | Tên MPMS không thống nhất: tr.1 và tr.10 dùng `Merchant Management System`, còn tr.6 dùng `Merchant Payment Management System`. Tài liệu này dùng tên làm việc “Hệ thống quản lý thanh toán cho đơn vị chấp nhận thanh toán (Merchant Payment Management System - MPMS)”. |
| 117 | Phần điểm chính của Visa MTT cho xe buýt mô tả xác minh không đồng (zero-amount VERIFY) ở tr.111-116 nhưng lại chứa tham số cấp phép số tiền danh nghĩa và trường PAYG; không dùng các trường này làm hợp đồng Visa. |
| 59, 61, 168 | Luồng Visa MTT dùng `VERIFY` 0 đồng cho thẻ mới rồi `AUTHORIZE`/`CAPTURE` tổng tiền, nhưng phần cổng ra lại chứa điều kiện “cấp phép danh nghĩa thành công”; đây là dấu vết sao chép PAYG, không dùng làm quy tắc Visa. |
| 124-125, 177-179 | Các trang về hạn mức trách nhiệm chia sẻ của Visa (Shared Liability Limit, SLL) vẫn dùng tên, danh sách và trường của rủi ro chuyến đầu Mastercard (First Ride Risk, FRR); phải xác nhận lại quy tắc Visa. |
| 174-176 | Trong phần MIDR của Visa metro, tr. 172 ghi 4 lần/14 ngày và SLL nhưng tr. 174-175 lại dùng bảng Mastercard với FRR và tối thiểu 9 lần/45 ngày; tr. 176 trộn trường PAYG/mô hình giống bán lẻ. Không dùng các chi tiết sao chép này làm quy tắc Visa. |
| 142 | Trang Mastercard PAYG cho metro lại ghi `transportationMode = URBAN_BUS`; không sao chép giá trị này vào triển khai metro. |
| 170 | Nằm trong chương Visa MTT Metro nhưng nội dung là bản lặp của Mastercard PAYG/FRR; không dùng tr.170 làm căn cứ Visa MTT. |
| 190 | Có câu nguồn chưa hoàn chỉnh: `PAYG, are not displayed`; chưa đủ cơ sở để diễn giải thành yêu cầu. |

---

# PHẦN I - NỀN TẢNG THANH TOÁN CHO NGƯỜI MỚI (PAYMENT FOUNDATION)

# 1. Hệ thống này giải quyết bài toán gì?

**[Diễn giải từ PDF, tr. 7-13, 20, 29 và 47-51]** Một đơn vị chấp nhận thanh toán (merchant) hoặc đơn vị vận hành vận tải (transit operator) có nhiều kênh nhận thanh toán (payment channel): trang web (website), ứng dụng (application/app), thiết bị chấp nhận thanh toán tại điểm bán (Point of Sale, POS), máy xác thực thẻ (validator) trên xe buýt, cổng kiểm soát (gate) tại metro, mã phản hồi nhanh (Quick Response, QR) và ví điện tử (e-wallet). Nếu mỗi kênh tự tích hợp trực tiếp với từng ngân hàng hoặc cổng thanh toán (payment gateway), hệ thống sẽ nhanh chóng trở nên khó quản lý:

- Mỗi cổng thanh toán có giao diện lập trình ứng dụng (Application Programming Interface, API), thông tin xác thực (credential) và mã phản hồi (response code) khác nhau;
- Một đơn vị chấp nhận thanh toán có thể có nhiều mã đơn vị chấp nhận thanh toán (Merchant ID, MID) và nhiều tổ chức thanh toán (acquirer);
- Cần chọn tuyến (route) theo phí, khả năng hỗ trợ và tổ chức thẻ (card scheme);
- Cần thống nhất quy tắc rủi ro (risk rule), mã thay thế dữ liệu thẻ (token), lịch sử, đối soát (reconciliation) và quyết toán (settlement);
- Vận tải còn có chạm vào (tap-in), chạm ra (tap-out), tính giá vé (fare calculation), gộp giao dịch/chuyến đi (aggregation), danh sách chặn (deny list) và thu hồi nợ (debt recovery).

Hệ thống quản lý thanh toán cho đơn vị chấp nhận thanh toán (Merchant Payment Management System, MPMS) được đặt ở giữa để làm **điều phối thanh toán (payment orchestration), quản lý đơn vị chấp nhận thanh toán (merchant management) và vận hành thanh toán vận tải (transit payment operations)**.

```mermaid
flowchart LR
    CUSTOMER[Chủ thẻ / Hành khách<br/>Cardholder / Passenger]
    CHANNEL[Trang web / Ứng dụng / POS / Máy xác thực / Cổng Metro<br/>Web / App / POS / Validator / Metro Gate]
    MPMS[MPMS / Trung tâm điều phối thanh toán<br/>Payment Hub]
    PSP[Nhà cung cấp dịch vụ thanh toán<br/>MPGS / NAPAS / Acquirer / Wallet]
    SCHEME[Tổ chức thẻ / Mạng nội địa<br/>Mastercard / Visa / JCB / Domestic Network]
    ISSUER[Ngân hàng phát hành<br/>Issuer Bank]

    CUSTOMER --> CHANNEL
    CHANNEL --> MPMS
    MPMS --> PSP
    PSP --> SCHEME
    SCHEME --> ISSUER
    ISSUER --> SCHEME --> PSP --> MPMS --> CHANNEL
```

Nói ngắn gọn:

> **Kênh (channel) biết khách đang mua gì hoặc đang đi chuyến nào; MPMS biết phải kiểm tra, định tuyến và ghi nhận giao dịch thế nào; cổng thanh toán, tổ chức thanh toán và tổ chức thẻ biết cách chuyển giao dịch tới ngân hàng phát hành và xử lý tài chính.**

---

# 2. Mô hình thanh toán thẻ bốn bên (four-party model)

**[Theo PDF] Nguồn vai trò và mô hình:** tr. 2-5. **[Diễn giải kỹ thuật]** Cột “Ví dụ trách nhiệm kỹ thuật” bổ sung ví dụ MID/TID từ tr. 15-16 và nghiệp vụ giá vé/hành trình từ tr. 48; đây không phải nội dung riêng của tr. 2-5.

| Thành phần | Vai trò | Ví dụ trách nhiệm kỹ thuật |
|---|---|---|
| Chủ thẻ (Cardholder) | Chủ thẻ/người trả tiền | Chạm thẻ, thực hiện xác thực khi được yêu cầu và nhận kết quả |
| Đơn vị chấp nhận thanh toán (Merchant) | Đơn vị bán hàng/dịch vụ | Tạo đơn hàng (order), tính giá và cung cấp hàng hóa/chuyến đi |
| Tổ chức thanh toán (Acquirer) | Ngân hàng/tổ chức cung cấp khả năng chấp nhận thẻ | Quản lý MID/TID, nhận giao dịch (transaction) và quyết toán cho đơn vị chấp nhận thanh toán |
| Ngân hàng phát hành (Issuer) | Ngân hàng phát hành thẻ/tài khoản cho chủ thẻ | Xử lý yêu cầu cấp phép và trả kết quả chấp thuận/từ chối (approve/decline) |
| Tổ chức/mạng thẻ (Card Scheme/Network) | Hạ tầng kết nối tổ chức thanh toán với ngân hàng phát hành | Định tuyến, quy tắc, bù trừ và quyết toán |

> **Lưu ý:** Bốn bên là chủ thẻ, đơn vị chấp nhận thanh toán, tổ chức thanh toán và ngân hàng phát hành. Tổ chức/mạng thẻ là hạ tầng kết nối, không phải "bên thứ năm" trong tên mô hình.

```mermaid
flowchart LR
    M[Đơn vị chấp nhận thanh toán<br/>Merchant] -->|Gửi yêu cầu thanh toán| A[Tổ chức thanh toán<br/>Acquirer]
    A -->|Yêu cầu cấp phép<br/>Authorization request| N[Tổ chức / Mạng thẻ<br/>Card Scheme / Network]
    N -->|Chuyển tới đúng ngân hàng| I[Ngân hàng phát hành<br/>Issuer]
    I -->|Chấp thuận / Từ chối<br/>Approve / Decline| N
    N --> A
    A --> M

    C[Chủ thẻ<br/>Cardholder] -->|Dùng thẻ| M
    I -->|Phát hành thẻ/tài khoản| C
```

## 2.1. Phân biệt cấp phép, ghi nhận thu tiền, bù trừ và quyết toán

**[Theo PDF, tr. 4]** Tài liệu gốc nêu ba bước chính là cấp phép, bù trừ và quyết toán.

**[Diễn giải kỹ thuật; thao tác `CAPTURE`/`PAY` ở PDF tr. 35-36, đối soát ở tr. 23-24 và 32]** Một lỗi phổ biến của người mới là xem `APPROVED` như tiền đã vào tài khoản đơn vị chấp nhận thanh toán. Thực tế các giai đoạn khác nhau:

1. **Cấp phép giao dịch (Authorization)**: ngân hàng phát hành chấp thuận giao dịch hoặc giữ hạn mức.
2. **Ghi nhận thu tiền (Capture)**: đơn vị chấp nhận thanh toán xác nhận số tiền cuối cùng cần thu. Một số mô hình dùng `PAY` để cấp phép và ghi nhận thu tiền trong cùng thao tác.
3. **Bù trừ (Clearing)**: bản ghi tài chính được trao đổi để tính nghĩa vụ giữa các bên.
4. **Quyết toán (Settlement)**: tiền ròng thực sự được chuyển sau bù trừ.
5. **Đối soát (Reconciliation)**: đơn vị chấp nhận thanh toán đối chiếu bản ghi của mình với cổng/tổ chức thanh toán để phát hiện thiếu, trùng, sai số tiền hoặc sai phí.

```mermaid
sequenceDiagram
    autonumber
    participant C as Chủ thẻ (Cardholder)
    participant M as Đơn vị chấp nhận thanh toán/MPMS
    participant A as Tổ chức/Cổng thanh toán
    participant S as Tổ chức thẻ (Card Scheme)
    participant I as Ngân hàng phát hành (Issuer)

    C->>M: Mua hàng / chạm thẻ (tap)
    M->>A: Yêu cầu cấp phép (Authorization)
    A->>S: Định tuyến yêu cầu cấp phép
    S->>I: Yêu cầu cấp phép
    I-->>S: Chấp thuận/Từ chối
    S-->>A: Phản hồi
    A-->>M: Phản hồi cấp phép

    Note over M,A: Sau khi số tiền cuối cùng được xác định
    M->>A: CAPTURE/PAY
    A-->>M: Chấp nhận ghi nhận thu tiền

    Note over A,I: Lô/tệp/thông điệp bù trừ (Clearing)
    A->>S: Bản ghi bù trừ
    S->>I: Bản ghi bù trừ

    Note over A,I: Quyết toán (Settlement) tiền ròng
    I-->>S: Nghĩa vụ quyết toán
    S-->>A: Quyết toán ròng
    A-->>M: Quyết toán cho đơn vị chấp nhận thanh toán
```

## 2.2. Ví dụ dễ hiểu

- Cấp phép giao dịch (authorization) giống việc ngân hàng nói: “Tôi chấp thuận giao dịch này tại thời điểm hiện tại.”
- Ghi nhận thu tiền (capture) giống việc đơn vị chấp nhận thanh toán nói: “Số tiền cuối cùng cần thu là 32.000 VND.”
- Bù trừ/quyết toán (clearing/settlement) là quy trình hậu kiểm nghĩa vụ và chuyển tiền ròng sau đó.

**[Theo PDF, tr. 60]** Trong mô hình trả tiền theo mức sử dụng của Mastercard (Pay As You Go, PAYG) cho metro, số tiền khi chạm vào có thể chỉ là **số tiền danh nghĩa (nominal amount)**; hệ thống phía sau tính chi phí cuối cùng của chuyến đi sau các lần chạm.

---

# 3. Các thuật ngữ phải thuộc trước khi lập trình (code)

**[Diễn giải thuật ngữ]** Bảng này chuẩn hóa cách gọi cho đội phát triển. Một số giải thích là kiến thức kỹ thuật bổ sung, không phải định nghĩa nguyên văn trong PDF.

| Thuật ngữ | Giải thích ngắn gọn |
|---|---|
| Hệ thống quản lý thanh toán cho đơn vị chấp nhận thanh toán (Merchant Payment Management System, MPMS) | Hệ thống trung tâm quản lý đơn vị chấp nhận thanh toán, giao dịch và vận hành thanh toán |
| Dịch vụ cổng thanh toán Mastercard (Mastercard Payment Gateway Services, MPGS) | Dịch vụ cổng thanh toán của Mastercard |
| Hệ thống thu soát vé tự động (Automated Fare Collection, AFC) | Hệ thống quản lý phương tiện thanh toán vé, thiết bị, giá vé, chuyến đi và hậu kiểm |
| Mã đơn vị chấp nhận thanh toán (Merchant ID, MID) | Mã do tổ chức/cổng thanh toán quản lý cho đơn vị chấp nhận thanh toán |
| Mã thiết bị đầu cuối (Terminal ID, TID) | Mã của POS, máy xác thực thẻ hoặc cổng kiểm soát |
| Mã ngành nghề đơn vị chấp nhận thanh toán (Merchant Category Code, MCC) | Mã phân loại lĩnh vực kinh doanh dùng trong thanh toán thẻ |
| Số tài khoản chính (Primary Account Number, PAN) | Số tài khoản thanh toán in/mã hóa trên thẻ; cần được bảo vệ theo Tiêu chuẩn bảo mật dữ liệu ngành thẻ (Payment Card Industry Data Security Standard, PCI DSS) |
| Số tài khoản chính nguồn (Funding Primary Account Number, FPAN) | PAN gốc đứng sau một thẻ hoặc biểu diễn được mã hóa thay thế |
| PAN đã che (Masked PAN) | Số thẻ đã che, ví dụ `520000******1234` |
| Giá trị băm PAN (PAN hash) | Giá trị phái sinh dùng cho nhu cầu so khớp theo thiết kế; không được mặc nhiên coi là nằm ngoài phạm vi PCI DSS |
| Mã thay thế dữ liệu thẻ (Token) | Giá trị thay thế PAN; phạm vi bảo mật phụ thuộc giải pháp mã hóa thay thế |
| Mã tham chiếu tài khoản thanh toán (Payment Account Reference, PAR) | Tham chiếu hỗ trợ liên kết các biểu diễn của cùng tài khoản thanh toán |
| Xác thực ba miền (3-D Secure, 3DS) | Cơ chế xác thực chủ thẻ trong thương mại điện tử (e-commerce) |
| Máy chủ kiểm soát truy cập (Access Control Server, ACS) | Hệ thống phía ngân hàng phát hành tham gia xác thực 3DS không tương tác (frictionless) hoặc có thử thách (challenge) |
| Chuẩn thẻ chip không tiếp xúc (EMV Contactless) | Chuẩn xử lý thẻ chip không tiếp xúc |
| Xác thực dữ liệu kết hợp (Combined Data Authentication, CDA) | Cơ chế xác thực dữ liệu của thẻ được tài liệu nguồn gọi là CDA |
| Mô hình giống bán lẻ (Retail-Like) | Giao dịch vận tải được xử lý gần giống giao dịch bán lẻ |
| Giao dịch biết trước giá vé (Known Fare Transaction, KFT) | Mô hình Visa trong đó giá vé được xác định khi giao dịch được tạo |
| Trả tiền theo mức sử dụng (Pay As You Go, PAYG) | Mô hình Mastercard gộp các chuyến/giá vé rồi thu tổng theo chu kỳ |
| Giao dịch di chuyển và vận tải (Mobility & Transport Transaction, MTT) | Khung giao dịch vận tải của Visa |
| Gộp giao dịch/chuyến đi (Aggregation) | Gộp nhiều lần chạm hoặc chuyến đi vào một chu kỳ thanh toán |
| Danh sách chặn (Deny List) | Danh sách tài khoản/phương tiện thanh toán không được phép tiếp tục hành trình theo quy tắc vận hành |
| Thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo (Merchant Initiated Debt Recovery, MIDR) | Quy trình đơn vị chấp nhận thanh toán chủ động thu lại số tiền còn nợ |
| Rủi ro chuyến đi đầu tiên (First Ride Risk, FRR) | Cơ chế rủi ro chuyến đầu tiên của Mastercard |
| Hạn mức trách nhiệm chia sẻ (Shared Liability Limit, SLL) | Cơ chế trách nhiệm chia sẻ được PDF trình bày trong luồng Visa MTT |
| Đảo yêu cầu cấp phép (Reversal) | Yêu cầu đảo/giải phóng một cấp phép khi giao dịch không hoàn tất hoặc không còn cần |
| Hủy giao dịch trước bù trừ (Void) | Hủy giao dịch theo vòng đời và khả năng của cổng thanh toán; không đồng nhất với hoàn tiền |
| Tính không tạo trùng khi gọi lặp (Idempotency) | Gửi lại cùng yêu cầu nhưng không tạo lần thu tiền hoặc trạng thái trùng |

---

# 4. MPMS là gì và không phải là gì?

## 4.1. MPMS là

**[Diễn giải từ PDF, tr. 10-13, 20, 23, 45 và 47-51]**

- Một lớp nhận yêu cầu thanh toán (payment request) từ nhiều kênh;
- Một bộ máy điều phối (orchestration engine) chọn MID/cổng thanh toán;
- Một điểm kiểm soát rủi ro (risk-control point) trước khi gửi giao dịch;
- Một nơi quản lý đơn vị chấp nhận thanh toán, dịch vụ và thiết bị đầu cuối;
- Một hệ thống đồng bộ lịch sử giao dịch, đối soát và báo cáo (reporting);
- Với vận tải: thêm giá vé, hành trình, gộp giao dịch/chuyến đi, danh sách chặn, thu hồi nợ và quản lý thiết bị (device management).

## 4.2. MPMS không mặc nhiên là

**[Diễn giải về ranh giới kiến trúc]** PDF mô tả MPMS là hệ thống quản lý và kết nối; không khẳng định MPMS đảm nhiệm các vai trò sau:

- Ngân hàng phát hành (issuer);
- Tổ chức thẻ (card scheme);
- Tổ chức thanh toán (acquirer);
- Hệ thống giữ tiền;
- Ví điện tử;
- Hệ thống ngân hàng lõi (core banking);
- Hệ thống quyết toán liên ngân hàng.

**[Đề xuất kỹ thuật]** Trong sản phẩm khả dụng tối thiểu (Minimum Viable Product, MVP), nên giữ MPMS ở vai trò **bộ điều phối thanh toán kỹ thuật (technical payment orchestrator)**: đơn vị chấp nhận thanh toán ký trực tiếp với tổ chức thanh toán/nhà cung cấp dịch vụ thanh toán (Payment Service Provider, PSP), sở hữu MID và nhận quyết toán trực tiếp. Điều này giảm đáng kể phạm vi pháp lý và vận hành dòng tiền.

---

# PHẦN II - KIẾN TRÚC MPMS

# 5. Bối cảnh hệ thống (System Context) - MPMS đứng ở đâu?

**[Diễn giải tổng hợp từ PDF] Nguồn:** tr. 7-13, 28, 41, 45, 47 và 50. Sơ đồ dưới đây là bản tổng hợp, không phải một sơ đồ nguyên văn trong PDF.

```mermaid
flowchart TB
    subgraph EDGE[Lớp tiếp nhận và thiết bị - PDF tr. 41, 43, 50]
        Passenger[Hành khách / Chủ thẻ<br/>Passenger / Cardholder]
        Admin[Quản trị viên đơn vị chấp nhận thanh toán<br/>Merchant Admin]
        Web[Trang web bán vé<br/>Ticket Website]
        App[Ứng dụng di động<br/>Mobile Application]
        Gate[Cổng xoay metro<br/>Metro Gate]
        Val[Máy xác thực thẻ xe buýt<br/>Bus Validator]
    end

    subgraph MPMS[Các mô-đun MPMS - PDF tr. 12, 47]
        APIGW[Cổng API / Cổng thiết bị<br/>API / Device Gateway]
        MM[Quản lý đơn vị chấp nhận thanh toán và thiết bị<br/>Merchant & Device Management]
        FARE[Bộ xử lý giá vé và hành trình<br/>Fare & Journey Engine]
        TX[Bộ điều phối giao dịch<br/>Transaction Orchestrator]
        RISK[Bộ xử lý rủi ro và danh sách chặn<br/>Risk & Deny List Engine]
        PAY[Dịch vụ kết nối thanh toán<br/>Payment Connector Service]
        FIN[Xử lý tài chính và đối soát<br/>Financial Processing & Reconciliation]
    end

    subgraph EXT[Hệ thống bên ngoài - PDF tr. 7-9, 12-13]
        MPGS[Cổng MPGS<br/>MPGS Gateway]
        NAPAS[Mạng / Cổng NAPAS<br/>NAPAS Network / Gateway]
        ACQ[Hệ thống tổ chức thanh toán<br/>Acquirer Host]
        WALLET[Ví điện tử<br/>E-Wallet]
        SCHEME[Tổ chức thẻ quốc tế<br/>International Card Scheme]
        ISSUER[Ngân hàng phát hành<br/>Issuer Bank]
    end

    Passenger --> Web & App & Gate & Val
    Admin --> MM
    Web & App & Gate & Val --> APIGW
    APIGW --> TX & FARE
    FARE --> TX
    TX --> RISK --> PAY
    MM --> TX
    PAY --> MPGS & NAPAS & ACQ & WALLET
    MPGS --> SCHEME
    ACQ --> SCHEME
    SCHEME --> ISSUER
    NAPAS --> ISSUER
    TX -.-> FIN
```

## 5.1. Hai luồng dữ liệu khác nhau

Người mới cần tách rõ:

### Luồng trọng yếu về độ trễ (latency-critical)

**[Đề xuất kỹ thuật]** `Thiết bị đầu cuối (Terminal) -> Xử lý giao dịch (Transaction Processing) -> Rủi ro (Risk) -> Bộ kết nối thanh toán (Payment Connector) -> Cổng thanh toán (Gateway)`

Luồng này ảnh hưởng trực tiếp thời gian mở cổng. Không nên gọi báo cáo, hệ thống phân tích kinh doanh (Business Intelligence, BI) hoặc tác vụ kế toán đồng bộ trong đường xử lý chính.

### Luồng hậu xử lý

**[Đề xuất kỹ thuật]** `Sự kiện giao dịch (Transaction Event) -> Lịch sử (History) -> Tài chính (Financial) -> Đối soát (Reconciliation) -> Báo cáo (Reporting)`

Luồng này có thể xử lý bất đồng bộ bằng bộ môi giới thông điệp hoặc luồng sự kiện (message broker/event stream).

---

# 6. Kiến trúc AFC năm lớp và cách ánh xạ (mapping) vào phần mềm

**[Theo PDF] Nguồn:** tr. 41-45. Tr. 40 chỉ là trang mục lục của phần AFC.

```mermaid
flowchart TB
    L1[Lớp 1 - Phương tiện thanh toán vé<br/>Layer 1 - Fare Media<br/>Tiền mặt, thẻ EMV, QR, thanh toán thiết bị, thẻ giao thông, ví]
    L2[Lớp 2 - Thiết bị tiền tuyến<br/>Layer 2 - Front-end Equipment<br/>Máy xác thực, cổng, di động, quầy dịch vụ, thiết bị kiểm tra]
    L3[Lớp 3 - Hệ thống tập trung<br/>Layer 3 - Concentrator<br/>Quản lý thiết bị, thu thập dữ liệu sử dụng]
    L4[Lớp 4 - Hệ thống phía sau vận tải<br/>Layer 4 - Transit Back Office<br/>Giá vé, hành trình, tài khoản, xử lý thanh toán]
    L5[Lớp 5 - Trung tâm bù trừ<br/>Layer 5 - Central Clearing House<br/>Bù trừ, quyết toán, báo cáo dùng chung, phân chia doanh thu]

    L1 --> L2 --> L3 --> L4 --> L5
```

**[Diễn giải]** Bảng sau ánh xạ các lớp AFC sang mô-đun MPMS; PDF tr. 45 chỉ khẳng định hai cấu trúc tương tự nhau, không quy định ánh xạ dữ liệu chi tiết.

| Lớp AFC (AFC Layer) | Ý nghĩa | Mô-đun (module) gần tương ứng trong MPMS |
|---|---|---|
| Lớp 1 (Layer 1) | Phương tiện thanh toán | Tham chiếu thẻ, token, QR hoặc ví |
| Lớp 2 (Layer 2) | Thiết bị tiếp xúc với hành khách | Ứng dụng thiết bị đầu cuối (terminal app), máy xác thực thẻ, cổng metro |
| Lớp 3 (Layer 3) | Thu thập và quản lý thiết bị | Quản lý thiết bị di động (Mobile Device Management, MDM), quản lý thiết bị và thu thập dữ liệu sử dụng |
| Lớp 4 (Layer 4) | Nghiệp vụ vận tải | Giá vé, hành trình, giao dịch, rủi ro và thanh toán |
| Lớp 5 (Layer 5) | Hậu kiểm tài chính | Bù trừ, quyết toán, tài chính, lịch sử, báo cáo và phân chia doanh thu |

**[Theo PDF, tr. 44]** Chức năng lớp 4 và lớp 5 có thể được tích hợp trong cùng một hệ thống, tùy quan hệ giữa các bên hoặc khi chỉ có một đơn vị vận hành.

**[Đề xuất kỹ thuật]** Dù cùng một nền tảng (platform), không nên trộn mô hình cơ sở dữ liệu (database model) và ranh giới giao dịch (transaction boundary) của hai lớp. Cấp phép thanh toán cần nhanh; đối soát có thể chạy theo lô (batch).

---

# 7. Bản đồ mô-đun (module) của MPMS

**[Diễn giải tổng hợp từ PDF] Nguồn tổng quát:** tr. 12-24 và 47-51. Sơ đồ này tổng hợp các mô-đun; chiều mũi tên không phải là thứ tự xử lý nguyên văn của PDF.

```mermaid
flowchart LR
    subgraph MM[Quản lý đơn vị chấp nhận thanh toán<br/>Merchant Management]
        MST[Đơn vị chấp nhận thanh toán / Dịch vụ / Thiết bị<br/>Merchant / Service / Terminal]
        IAM[Tài khoản và truy cập<br/>Account & Access]
        LP[Khách hàng thân thiết và khuyến mại<br/>Loyalty & Promotion]
    end

    subgraph TM[Quản lý giao dịch<br/>Transaction Management]
        TP[Xử lý giao dịch<br/>Transaction Processing]
        RISK[Quản lý rủi ro<br/>Risk Management]
        PAY[Xử lý thanh toán<br/>Payment Processing]
    end

    subgraph OM[Quản lý vận hành<br/>Operation Management]
        FIN[Xử lý tài chính<br/>Financial Processing]
        HIST[Lịch sử giao dịch<br/>Historical Transaction]
        REPORT[Báo cáo<br/>Reporting]
    end

    subgraph TRANSIT[Phần mở rộng vận tải<br/>Transit Extension]
        FARE[Giá vé và hành trình<br/>Fare & Journey]
        DEVICE[Quản lý thiết bị<br/>Device Management]
        LIST[Danh sách chặn / nợ / FRR<br/>Deny / Debt / FRR Lists]
    end

    MST --> TP
    IAM --> TP
    LP --> TP
    FARE --> TP
    DEVICE --> TP
    LIST --> RISK
    TP --> RISK --> PAY
    TP --> HIST
    PAY --> HIST
    HIST --> FIN --> REPORT
    HIST --> REPORT
    FIN --> LIST
```

## 7.1. Quản lý đơn vị chấp nhận thanh toán, dịch vụ và thiết bị đầu cuối (Merchant/Service/Terminal Management)

**[Theo PDF, tr. 15-16] Trách nhiệm**

- Hồ sơ đơn vị chấp nhận thanh toán (merchant profile);
- Hợp đồng và thiết lập giá với tổ chức thanh toán (acquirer contract/pricing);
- MID, MCC và cổng thanh toán;
- Nhà cung cấp dịch vụ (service provider) và mã dịch vụ (Service ID);
- TID và vị trí thiết bị đầu cuối (terminal location);
- Mô hình tích hợp (integration model): trang thanh toán do MPGS cung cấp (Hosted Checkout), phiên thanh toán do MPGS lưu trữ (Hosted Session), thanh toán trực tiếp (Direct Payment);
- Hồ sơ định tuyến (routing profile);
- Loại giao dịch: cấp phép, ghi nhận thu tiền, mua hàng, hủy trước bù trừ, hoàn tiền, xác minh và mã hóa thay thế (`AUTH`, `CAPTURE`, `PURCHASE`, `VOID`, `REFUND`, `VERIFY`, `TOKENIZE`).

**[Diễn giải] Đầu vào (input):** cấu hình từ đơn vị chấp nhận thanh toán/tổ chức thanh toán.

**[Diễn giải] Đầu ra (output):** hồ sơ cấu hình cho xử lý giao dịch, rủi ro, thanh toán và báo cáo.

**[Đề xuất kỹ thuật]** Hồ sơ chạy thực tế nên được quản lý phiên bản (version). Mô-đun cấu hình không nên tự xử lý cấp phép trong thời gian chạy (runtime authorization) hoặc lưu dữ liệu thẻ thô (raw card data).

## 7.2. Quản lý tài khoản (Account Management)

**[Theo PDF, tr. 15 và 17; MFA ở tr. 33]**

- Người dùng quản trị/người vận hành (admin/operator user);
- Người dùng khách hàng (client user);
- Người dùng của nhà cung cấp dịch vụ (service-provider user);
- Kiểm soát truy cập theo vai trò (Role-Based Access Control, RBAC) theo mô-đun;
- Xác thực đa yếu tố (Multi-Factor Authentication, MFA);
- Trạng thái xác minh khách hàng (Know Your Customer, KYC) và thông tin xác thực khách hàng.

**[Đề xuất kỹ thuật]** Không tự xây hệ thống xác thực (authentication) nếu doanh nghiệp đã có nhà cung cấp định danh (Identity Provider, IdP). Dùng Kết nối định danh mở (OpenID Connect, OIDC) và giao thức ủy quyền mở phiên bản 2.0 (Open Authorization 2.0, OAuth 2.0); MPMS quản lý vai trò, quyền, phạm vi đơn vị chấp nhận thanh toán và chính sách phê duyệt (approval policy).

## 7.3. Khách hàng thân thiết và khuyến mại (Loyalty & Promotion)

**[Theo PDF, tr. 15, 18 và 23-24]**

- Tỷ lệ tích/đổi điểm (earn/burn rate);
- Số dư điểm thưởng (loyalty balance);
- Thời gian, quy tắc và nguồn tài trợ khuyến mại (promotion period/rule/funding);
- Thứ tự áp dụng chương trình;
- Kế toán điểm thưởng/khuyến mại (loyalty/promotion accounting).

**[Đề xuất kỹ thuật] Rủi ro thiết kế:** xử lý điểm thưởng không được làm chậm đường thanh toán. Nên tính bất đồng bộ sau khi thanh toán/hành trình đạt trạng thái phù hợp.

## 7.4. Xử lý giao dịch (Transaction Processing)

**[Theo PDF, tr. 20, 26 và 28]** Đây là mô-đun điều phối chính:

- Nhận yêu cầu;
- Xác định Service ID/MID và hồ sơ xử lý;
- Chọn cổng thanh toán;
- Chuyển giao dịch qua quản lý rủi ro và xử lý thanh toán;
- Đồng bộ dữ liệu giao dịch cho lịch sử và xử lý tài chính.

**[Đề xuất kỹ thuật]** Mô-đun này cũng nên kiểm tra tính không tạo trùng khi gọi lặp, quản lý trạng thái, quá thời gian chờ, thử lại/truy vấn/đảo giao dịch và phát sự kiện cho lịch sử/tài chính.

## 7.5. Quản lý rủi ro (Risk Management)

**[Theo PDF, tr. 20-21 và 30]**

- Danh sách tích cực/tiêu cực (positive/negative list);
- Quy tắc theo mã nhận diện ngân hàng (Bank Identification Number, BIN), thẻ, email, số di động, quốc gia và địa chỉ giao thức Internet (Internet Protocol, IP);
- Tần suất theo số lượng (count velocity);
- Tần suất theo giá trị (value-based velocity);
- Ngưỡng riêng của đơn vị chấp nhận thanh toán (merchant threshold);
- Quy tắc tùy chỉnh (custom rule);
- Kết quả quy tắc: cho qua, cảnh báo hoặc từ chối (pass/warning/reject).

**[Đề xuất kỹ thuật]** Nếu nghiệp vụ yêu cầu, có thể bổ sung xem xét thủ công, ràng buộc tuyến hoặc yêu cầu xác thực; các hành động này không được PDF quy định.

## 7.6. Xử lý thanh toán (Payment Processing)

**[Theo PDF, tr. 20-21, 29, 31 và 51]**

- Kết nối API và thông điệp theo chuẩn ISO 8583 với MPGS, NAPAS, tổ chức thanh toán và ví;
- Thông tin xác thực, chứng thư và tham chiếu khóa;
- Tương tác với kho mã thay thế/kho dữ liệu thẻ (Token/Card Data Vault);
- Các thao tác thanh toán và danh sách phục vụ vận tải ở tr. 51.

**[Đề xuất kỹ thuật]** Dùng bộ chuyển đổi (adapter) theo nhà cung cấp, chuẩn hóa mã phản hồi, hỗ trợ truy vấn trạng thái/đảo giao dịch và theo dõi tình trạng bộ kết nối (connector health).

## 7.7. Lịch sử giao dịch (Historical Transaction)

**[Theo PDF, tr. 23-24]**

- Bản ghi giao dịch, bao gồm ngày giao dịch, MID, Service ID, phương thức thanh toán, số tiền và các mã tham chiếu;
- Nhật ký yêu cầu/phản hồi API;
- Mã chấp thuận/mã phản hồi (approval/response code);
- Trạng thái đối soát và quyết toán;
- Dữ liệu cho bảng điều khiển phía trước (front-end dashboard).

**[Đề xuất kỹ thuật]** Chuẩn hóa bản ghi giao dịch, che dữ liệu nhạy cảm trong yêu cầu/phản hồi, lưu dòng thời gian thay đổi trạng thái và cung cấp nguồn dữ liệu cho cổng hỗ trợ.

## 7.8. Xử lý tài chính (Financial Processing)

**[Theo PDF, tr. 23-24 và 32]**

- Quy tắc kế toán (accounting rule);
- Phí xử lý/hoa hồng (processing fee/commission);
- Tích hợp hóa đơn (invoice integration);
- Đối soát và quyết toán;
- Kế toán điểm thưởng/khuyến mại;
- Báo cáo bản ghi khớp, không khớp, đã quyết toán và chưa quyết toán.

## 7.9. Báo cáo (Reporting)

**[Theo PDF, tr. 23-24]**

- Sản lượng giao dịch (volume) theo MID/Service ID;
- Phí xử lý;
- Giao dịch chờ quyết toán (pending settlement);
- Sai lệch đối soát (reconciliation mismatch);
- Sản lượng thanh toán qua MPGS, NAPAS và các báo cáo khác.

**[Diễn giải từ PDF, tr. 49]** Dữ liệu giám sát thiết bị có thể làm đầu vào cho báo cáo vận hành; PDF không định nghĩa sẵn chỉ số hiệu năng cổng thanh toán/thiết bị.

## 7.10. Quản lý giá vé (Fare Management)

**[Theo PDF, tr. 44 và 48; lịch sử hành trình ở tr. 43]**

- Ga, tuyến, chuyến và loại giá vé (station/route/trip/fare type);
- Chạm vào/chạm ra;
- Tính giá vé;
- Gộp giao dịch/chuyến đi;
- Trạng thái thanh toán vé;
- Danh sách chặn, thu hồi nợ và FRR;
- Lịch sử hành trình của hành khách.

**[Đề xuất kỹ thuật]** Bổ sung logic ghép các lần chạm thành hành trình (journey matching) khi triển khai mô hình chạm vào/chạm ra.

## 7.11. Quản lý thiết bị (Device Management)

**[Theo PDF, tr. 49-50]**

- Thông tin thiết bị đầu cuối, TID, vị trí và phương tiện;
- Phiên bản ứng dụng/phần sụn (app/firmware version);
- Loại, trạng thái và nhật ký kết nối;
- Hiệu năng bộ nhớ, trạng thái phần cứng và hoạt động ứng dụng;
- Hồ sơ vận tải EMV (EMV transit profile);
- Phiên bản danh sách chặn.

**[Đề xuất kỹ thuật]** Bổ sung triển khai từ xa và quay lui phiên bản (remote deployment/rollback); PDF chỉ nêu cập nhật ứng dụng và giám sát phiên bản.

---

# 8. Kiến trúc triển khai logic (Logical Deployment Architecture)

Phần này là **[Đề xuất kỹ thuật]** để biến các mô-đun trong PDF thành hệ thống có thể triển khai.

```mermaid
flowchart TB
    subgraph DMZ["Vùng biên và vùng phi quân sự mạng<br/>Edge and Demilitarized Zone - DMZ"]
        WAF["Tường lửa ứng dụng web và chống DDoS<br/>Web Application Firewall and DDoS Protection"]
        APIGW["Cổng API<br/>API Gateway"]
        DEVGW["Cổng thiết bị dùng mTLS<br/>Device Gateway with mutual TLS"]
    end

    subgraph APP["Vùng ứng dụng<br/>Application Zone"]
        MerchantSvc["Dịch vụ cấu hình đơn vị chấp nhận thanh toán<br/>Merchant Config Service"]
        FareSvc["Dịch vụ giá vé và hành trình<br/>Fare and Journey Service"]
        TxSvc["Bộ điều phối giao dịch<br/>Transaction Orchestrator"]
        RiskSvc["Bộ xử lý rủi ro<br/>Risk Engine"]
        ConnectorSvc["Dịch vụ kết nối thanh toán<br/>Payment Connector Service"]
        DebtSvc["Dịch vụ thu hồi nợ<br/>Debt Recovery Service"]
        DeviceSvc["Dịch vụ quản lý thiết bị<br/>Device Management Service"]
        FinanceSvc["Đối soát và tài chính<br/>Reconciliation and Finance"]
        QuerySvc["Truy vấn lịch sử và API báo cáo<br/>History Query and Reporting API"]
        Worker["Bộ lập lịch và tiến trình theo lô<br/>Scheduler and Batch Workers"]
    end

    subgraph DATA["Vùng dữ liệu<br/>Data Zone"]
        OLTP["Cơ sở dữ liệu xử lý giao dịch trực tuyến<br/>Online Transaction Processing - OLTP"]
        Ledger["Sổ cái giao dịch bất biến<br/>Immutable Transaction Ledger"]
        Cache["Redis và bộ nhớ đệm phân tán<br/>Redis and Distributed Cache"]
        MQ["Bộ môi giới thông điệp<br/>Message Broker"]
        DWH["Kho dữ liệu báo cáo<br/>Data Warehouse - DWH"]
        ObjectStore["Kho tệp và đối tượng<br/>File and Object Storage"]
    end

    subgraph CDE["Môi trường dữ liệu chủ thẻ<br/>Cardholder Data Environment - CDE"]
        Vault["Kho mã thay thế và dữ liệu thẻ<br/>Token and Card Data Vault"]
        HSM["Mô-đun bảo mật phần cứng và quản lý khóa<br/>HSM and KMS"]
        SecureConnector["Bộ kết nối thanh toán tuân thủ PCI<br/>PCI Payment Connector"]
    end

    subgraph EXT["Hệ thống bên ngoài<br/>External Systems"]
        MPGS[MPGS]
        NAPAS[NAPAS]
        ACQ["Tổ chức thanh toán<br/>Acquirer"]
        MDM["Nhà cung cấp quản lý thiết bị<br/>MDM and Terminal Vendor"]
    end

    WAF --> APIGW
    DEVGW --> TxSvc
    APIGW --> MerchantSvc
    APIGW --> FareSvc
    APIGW --> TxSvc
    TxSvc --> RiskSvc --> ConnectorSvc
    ConnectorSvc --> SecureConnector
    SecureConnector --> Vault
    Vault --> SecureConnector
    SecureConnector --> HSM
    HSM --> SecureConnector
    SecureConnector --> MPGS
    SecureConnector --> NAPAS
    SecureConnector --> ACQ
    TxSvc --> OLTP
    TxSvc --> Ledger
    TxSvc --> Cache
    TxSvc --> MQ
    MQ --> DebtSvc
    MQ --> FinanceSvc
    MQ --> QuerySvc
    Worker --> DebtSvc
    FinanceSvc --> ObjectStore
    QuerySvc --> DWH
    DeviceSvc --> MDM
    MDM --> DeviceSvc
```

**Cách đọc phóng to.** Ba lát cắt dưới đây chỉ lặp lại các thành phần và quan hệ trong sơ đồ tổng quan, không bổ sung luồng nghiệp vụ mới. Thành phần xuất hiện ở cuối lát cắt trước và đầu lát cắt sau là điểm nối để đối chiếu.

**Lát cắt 8-A - Tiếp nhận và điều phối ứng dụng.** Phóng to đường đi từ vùng biên tới bộ điều phối, bộ xử lý rủi ro và dịch vụ kết nối thanh toán.

```mermaid
%%{init: {"flowchart": {"subGraphTitleMargin": {"top": 16, "bottom": 28}}}}%%
flowchart LR
    subgraph DMZ["Vùng biên và vùng phi quân sự mạng<br/>Edge and Demilitarized Zone - DMZ"]
        direction TB
        WAF["Tường lửa ứng dụng web và chống DDoS<br/>Web Application Firewall and DDoS Protection"]
        APIGW["Cổng API<br/>API Gateway"]
        DEVGW["Cổng thiết bị dùng mTLS<br/>Device Gateway with mutual TLS"]
    end

    subgraph APP["Vùng ứng dụng<br/>Application Zone"]
        direction TB
        MerchantSvc["Dịch vụ cấu hình đơn vị chấp nhận thanh toán<br/>Merchant Config Service"]
        FareSvc["Dịch vụ giá vé và hành trình<br/>Fare and Journey Service"]
        TxSvc["Bộ điều phối giao dịch<br/>Transaction Orchestrator"]
        RiskSvc["Bộ xử lý rủi ro<br/>Risk Engine"]
        ConnectorSvc["Dịch vụ kết nối thanh toán<br/>Payment Connector Service"]
    end

    WAF --> APIGW
    DEVGW --> TxSvc
    APIGW --> MerchantSvc
    APIGW --> FareSvc
    APIGW --> TxSvc
    TxSvc --> RiskSvc --> ConnectorSvc
```

**Lát cắt 8-B - Thanh toán, CDE và hệ thống bên ngoài.** Tiếp tục từ dịch vụ kết nối thanh toán tới vùng dữ liệu chủ thẻ và các đầu mối thanh toán.

```mermaid
%%{init: {"flowchart": {"subGraphTitleMargin": {"top": 16, "bottom": 28}}}}%%
flowchart LR
    subgraph APP["Vùng ứng dụng<br/>Application Zone"]
        ConnectorSvc["Dịch vụ kết nối thanh toán<br/>Payment Connector Service"]
    end

    subgraph CDE["Môi trường dữ liệu chủ thẻ<br/>Cardholder Data Environment - CDE"]
        direction TB
        Vault["Kho mã thay thế và dữ liệu thẻ<br/>Token and Card Data Vault"]
        HSM["Mô-đun bảo mật phần cứng và quản lý khóa<br/>HSM and KMS"]
        SecureConnector["Bộ kết nối thanh toán tuân thủ PCI<br/>PCI Payment Connector"]
    end

    subgraph EXT["Hệ thống bên ngoài<br/>External Systems"]
        direction TB
        MPGS[MPGS]
        NAPAS[NAPAS]
        ACQ["Tổ chức thanh toán<br/>Acquirer"]
    end

    ConnectorSvc --> SecureConnector
    SecureConnector --> Vault
    Vault --> SecureConnector
    SecureConnector --> HSM
    HSM --> SecureConnector
    SecureConnector --> MPGS
    SecureConnector --> NAPAS
    SecureConnector --> ACQ
```

**Lát cắt 8-C - Dữ liệu, sự kiện và vận hành nền.** Phóng to các nhánh lưu trữ, xử lý bất đồng bộ, báo cáo, thu hồi nợ và quản lý thiết bị.

```mermaid
%%{init: {"flowchart": {"subGraphTitleMargin": {"top": 16, "bottom": 28}}}}%%
flowchart TB
    subgraph APP["Vùng ứng dụng<br/>Application Zone"]
        direction TB
        TxSvc["Bộ điều phối giao dịch<br/>Transaction Orchestrator"]
        DebtSvc["Dịch vụ thu hồi nợ<br/>Debt Recovery Service"]
        DeviceSvc["Dịch vụ quản lý thiết bị<br/>Device Management Service"]
        FinanceSvc["Đối soát và tài chính<br/>Reconciliation and Finance"]
        QuerySvc["Truy vấn lịch sử và API báo cáo<br/>History Query and Reporting API"]
        Worker["Bộ lập lịch và tiến trình theo lô<br/>Scheduler and Batch Workers"]
    end

    subgraph DATA["Vùng dữ liệu<br/>Data Zone"]
        direction TB
        OLTP["Cơ sở dữ liệu xử lý giao dịch trực tuyến<br/>Online Transaction Processing - OLTP"]
        Ledger["Sổ cái giao dịch bất biến<br/>Immutable Transaction Ledger"]
        Cache["Redis và bộ nhớ đệm phân tán<br/>Redis and Distributed Cache"]
        MQ["Bộ môi giới thông điệp<br/>Message Broker"]
        DWH["Kho dữ liệu báo cáo<br/>Data Warehouse - DWH"]
        ObjectStore["Kho tệp và đối tượng<br/>File and Object Storage"]
    end

    subgraph EXT["Hệ thống bên ngoài<br/>External Systems"]
        MDM["Nhà cung cấp quản lý thiết bị<br/>MDM and Terminal Vendor"]
    end

    TxSvc --> OLTP
    TxSvc --> Ledger
    TxSvc --> Cache
    TxSvc --> MQ
    MQ --> DebtSvc
    MQ --> FinanceSvc
    MQ --> QuerySvc
    Worker --> DebtSvc
    FinanceSvc --> ObjectStore
    QuerySvc --> DWH
    DeviceSvc --> MDM
    MDM --> DeviceSvc
```

## 8.1. Bắt đầu bằng kiến trúc nguyên khối mô-đun hay vi dịch vụ?

**Khuyến nghị thực tế:**

- MVP nhỏ, một cổng thanh toán, một đơn vị vận hành: bắt đầu bằng **kiến trúc nguyên khối mô-đun (modular monolith)** nhưng chia mô-đun và lược đồ dữ liệu rõ ràng.
- Tách sớm các ranh giới (boundary) có rủi ro/tải khác biệt: bộ kết nối thanh toán/CDE, cổng thiết bị và tiến trình đối soát.
- Chỉ tách toàn bộ thành **vi dịch vụ (microservices)** khi có nhu cầu mở rộng tải (scaling), phân định nhóm sở hữu (team ownership) hoặc tuân thủ (compliance) rõ ràng.

---

# 9. Ranh giới bảo mật (Security Boundary) và dữ liệu thẻ

**[Theo PDF] Nguồn:** tr. 20 và 31 cho quản lý khóa, mã thay thế (token), giá trị băm PAN (PAN hash), PAN đã che, PAR và kho dữ liệu thẻ; tr. 191-192 cho dữ liệu Mastercard không tiếp xúc (Mastercard Contactless) trong nghiệp vụ vận tải.

**[Đề xuất kỹ thuật]** Sơ đồ sau đây đề xuất cách phân vùng; PDF không định nghĩa ranh giới CDE, HSM hoặc các luồng dữ liệu chi tiết như sơ đồ.

```mermaid
flowchart LR
    Terminal["Thiết bị, trang web và ứng dụng<br/>Terminal, Web and App"]
    CDE["Môi trường dữ liệu chủ thẻ - CDE<br/>Bộ kết nối an toàn, kho dữ liệu và HSM"]
    Business["Dịch vụ nghiệp vụ<br/>Giá vé, hành trình và báo cáo"]
    Gateway["MPGS, NAPAS và tổ chức thanh toán"]

    Terminal -->|Dữ liệu EMV và thẻ đã mã hóa| CDE
    CDE -->|Token, PAR và PAN đã che| Business
    Business -->|Ý định thanh toán và tham chiếu token| CDE
    CDE -->|Yêu cầu thanh toán| Gateway
    Gateway -->|Phản hồi thanh toán| CDE
    CDE -->|Kết quả đã chuẩn hóa| Business
```

**[Theo PDF, tr. 191-192] Nguyên tắc được nêu trực tiếp cho Mastercard Contactless trong vận tải:**

- Dữ liệu giao dịch Mastercard Contactless nhạy cảm không được lưu sau khi cấp phép;
- Hệ thống phía sau vận tải nên tách dữ liệu Mastercard Contactless càng sớm càng tốt và không đưa dữ liệu đó vào hệ thống không thực sự cần;
- Thành phần thanh toán giải mã dữ liệu khi cần, trích xuất PAN và chia sẻ PAN với kho dữ liệu thẻ cùng mã thay thế vận tải (transit token) nếu có.

**[Theo PDF, tr. 20 và 31]** Mô-đun xử lý thanh toán có quản lý khóa và kho mã thay thế/dữ liệu thẻ với các giá trị như thẻ đã mã hóa, giá trị băm PAN (PAN hash), PAN đã che, mã thay thế (token) và PAR.

**[Đề xuất kỹ thuật; phải đối chiếu PCI DSS và yêu cầu tích hợp hiện hành]**

- Không lưu giá trị/mã xác minh thẻ (Card Verification Value/Card Verification Code, CVV/CVC), số định danh cá nhân (Personal Identification Number, PIN)/khối PIN, dữ liệu dải từ (track data) hoặc dữ liệu xác thực nhạy cảm sau cấp phép;
- Dịch vụ nghiệp vụ chỉ dùng `payment_instrument_id`, mã thay thế (token), giá trị băm PAN (PAN hash), PAR hoặc PAN đã che khi phạm vi và biện pháp bảo vệ tương ứng đã được phê duyệt; không mặc nhiên coi các giá trị này là nằm ngoài phạm vi PCI DSS;
- Bí mật của cổng thanh toán được lưu trong kho bí mật, HSM hoặc hệ thống quản lý khóa (Key Management System, KMS), không nằm trong mã nguồn;
- Nhật ký phải che tải trọng (payload) và không ghi PAN/bản mã EMV thô;
- Thiết bị dùng bảo mật lớp truyền tải hai chiều (mutual TLS, mTLS), chứng thư thiết bị, số thứ tự chống phát lại (anti-replay sequence) và cấu hình được ký (signed configuration).

---

# 10. Luồng cấu hình và phát hành hồ sơ thời gian chạy (runtime profile publishing)

**[Theo PDF] Nguồn:** tr. 16-18, 21 và 24 cho các nhóm cấu hình; tr. 27 cho luồng cấu hình và đồng bộ dữ liệu mức cao.

**[Đề xuất kỹ thuật dựa trên PDF tr. 27]** PDF không quy định cơ chế người tạo-người duyệt, kho cấu hình theo phiên bản, luồng sự kiện (event bus) hoặc phản hồi xác nhận; sơ đồ sau là thiết kế bổ sung.

```mermaid
sequenceDiagram
    autonumber
    participant Admin as Quản trị viên đơn vị chấp nhận thanh toán
    participant Config as Dịch vụ cấu hình đơn vị chấp nhận thanh toán
    participant Approval as Phê duyệt người tạo-người duyệt
    participant Store as Kho cấu hình theo phiên bản
    participant Bus as Luồng sự kiện (Event Bus)
    participant Tx as Dịch vụ giao dịch
    participant Risk as Bộ xử lý rủi ro
    participant Pay as Bộ kết nối thanh toán
    participant Device as Quản lý thiết bị

    Admin->>Config: Tạo/sửa đơn vị chấp nhận thanh toán, MID, TID, định tuyến, giá vé, rủi ro
    Config->>Config: Kiểm tra MCC, MID, tham chiếu xác thực, thời gian hiệu lực
    Config->>Approval: Gửi phê duyệt
    Approval-->>Config: Đã phê duyệt
    Config->>Store: Lưu phiên bản mới
    Config->>Bus: ConfigPublished(version)
    Bus-->>Tx: Nạp lại định tuyến/hồ sơ
    Bus-->>Risk: Nạp lại quy tắc rủi ro
    Bus-->>Pay: Nạp lại tham chiếu bộ kết nối
    Bus-->>Device: Phát hành hồ sơ thiết bị/giá vé/danh sách
    Device-->>Config: Xác nhận theo TID và phiên bản
```

**Cách đọc phóng to.** Hai lát cắt dưới đây giữ nguyên thông điệp và thứ tự của sơ đồ tổng quan. Sự kiện `ConfigPublished(version)` được lặp tại ranh giới để nối hai lát cắt, không phải một lần phát hành bổ sung.

**Lát cắt 10-A - Tạo, kiểm tra, phê duyệt và lưu phiên bản cấu hình.** Tương ứng các bước 1-6 trong sơ đồ tổng quan.

```mermaid
sequenceDiagram
    participant Admin as Quản trị viên đơn vị chấp nhận thanh toán
    participant Config as Dịch vụ cấu hình đơn vị chấp nhận thanh toán
    participant Approval as Phê duyệt người tạo-người duyệt
    participant Store as Kho cấu hình theo phiên bản
    participant Bus as Luồng sự kiện (Event Bus)

    Admin->>Config: Tạo/sửa đơn vị chấp nhận thanh toán, MID, TID, định tuyến, giá vé, rủi ro
    Config->>Config: Kiểm tra MCC, MID, tham chiếu xác thực, thời gian hiệu lực
    Config->>Approval: Gửi phê duyệt
    Approval-->>Config: Đã phê duyệt
    Config->>Store: Lưu phiên bản mới
    Config->>Bus: ConfigPublished(version)
```

**Lát cắt 10-B - Phát hành cấu hình và xác nhận từ thiết bị.** Tương ứng các bước 6-11 trong sơ đồ tổng quan; bước 6 được lặp làm điểm nối.

```mermaid
sequenceDiagram
    participant Config as Dịch vụ cấu hình đơn vị chấp nhận thanh toán
    participant Bus as Luồng sự kiện (Event Bus)
    participant Tx as Dịch vụ giao dịch
    participant Risk as Bộ xử lý rủi ro
    participant Pay as Bộ kết nối thanh toán
    participant Device as Quản lý thiết bị

    Config->>Bus: ConfigPublished(version)
    Bus-->>Tx: Nạp lại định tuyến/hồ sơ
    Bus-->>Risk: Nạp lại quy tắc rủi ro
    Bus-->>Pay: Nạp lại tham chiếu bộ kết nối
    Bus-->>Device: Phát hành hồ sơ thiết bị/giá vé/danh sách
    Device-->>Config: Xác nhận theo TID và phiên bản
```

**[Đề xuất kỹ thuật]** Mọi cấu hình ảnh hưởng tài chính phải có:

- `version`;
- `effective_from`;
- `effective_to`;
- cơ chế người tạo-người duyệt (maker-checker);
- bản sai khác phục vụ kiểm toán (audit diff);
- triển khai thăm dò (canary rollout);
- quay lui phiên bản (rollback).

---

# 11. Chuỗi xử lý giao dịch trong thời gian chạy (Transaction Runtime Pipeline)

**[Theo PDF] Nguồn:** tr. 26 và 28-31 cho luồng mức cao qua xử lý giao dịch, rủi ro, thanh toán, cổng thanh toán và đồng bộ dữ liệu.

**[Đề xuất kỹ thuật]** Chi tiết xác thực, giới hạn tốc độ, chống phát lại, tính không tạo trùng khi gọi lặp (idempotency), bộ nhớ đệm, sổ cái và luồng sự kiện (event bus) trong sơ đồ sau không được PDF quy định.

```mermaid
sequenceDiagram
    autonumber
    participant Ch as Kênh/Thiết bị đầu cuối
    participant API as Cổng API/Thiết bị
    participant TP as Bộ điều phối giao dịch
    participant Cfg as Bộ nhớ đệm cấu hình
    participant Risk as Bộ xử lý rủi ro
    participant Pay as Bộ kết nối thanh toán
    participant PSP as MPGS/NAPAS/Tổ chức thanh toán
    participant Hist as Sổ cái giao dịch
    participant Event as Luồng sự kiện

    Ch->>API: Yêu cầu thanh toán/chạm + khóa lũy đẳng (idempotency key)
    API->>API: Xác thực, phân quyền, giới hạn tốc độ, chống phát lại
    API->>TP: Yêu cầu chuẩn hóa
    TP->>Hist: Tạo bản ghi RECEIVED
    TP->>Cfg: Xác định đơn vị chấp nhận thanh toán/dịch vụ/MID/định tuyến
    Cfg-->>TP: Hồ sơ thời gian chạy
    TP->>Risk: Đánh giá bối cảnh giao dịch

    alt Bị quy tắc rủi ro từ chối
        Risk-->>TP: REJECT + lý do
        TP->>Hist: Đánh dấu DECLINED
        TP-->>API: Bị từ chối
        API-->>Ch: Phản hồi
    else Được cho phép
        Risk-->>TP: ALLOW/WARN + ràng buộc tuyến
        TP->>Pay: Cấp phép/xác minh/thanh toán (AUTHORIZE/VERIFY/PAY)
        Pay->>PSP: Yêu cầu riêng theo nhà cung cấp
        PSP-->>Pay: Phản hồi của nhà cung cấp
        Pay-->>TP: Kết quả chuẩn hóa
        TP->>Hist: Lưu tham chiếu nhà cung cấp + trạng thái
        TP->>Event: Phát sự kiện PaymentResult (Publish)
        TP-->>API: Phản hồi chuẩn hóa
        API-->>Ch: Phản hồi
    end
```

**Cách đọc phóng to.** Ba lát cắt dưới đây giữ nguyên participant, thông điệp, hướng mũi tên và thứ tự của sơ đồ tổng quan. Các lát cắt của nhánh được cho phép cùng nằm trong một lần xử lý, không biểu thị các giao dịch tách rời.

**Lát cắt 11-A - Tiếp nhận, chuẩn hóa, tra cứu cấu hình và nhánh từ chối.** Tương ứng các bước 1-11 trong sơ đồ tổng quan, bao gồm nhánh bị quy tắc rủi ro từ chối.

```mermaid
sequenceDiagram
    participant Ch as Kênh/Thiết bị đầu cuối
    participant API as Cổng API/Thiết bị
    participant TP as Bộ điều phối giao dịch
    participant Cfg as Bộ nhớ đệm cấu hình
    participant Risk as Bộ xử lý rủi ro
    participant Hist as Sổ cái giao dịch

    Ch->>API: Yêu cầu thanh toán/chạm + khóa lũy đẳng (idempotency key)
    API->>API: Xác thực, phân quyền, giới hạn tốc độ, chống phát lại
    API->>TP: Yêu cầu chuẩn hóa
    TP->>Hist: Tạo bản ghi RECEIVED
    TP->>Cfg: Xác định đơn vị chấp nhận thanh toán/dịch vụ/MID/định tuyến
    Cfg-->>TP: Hồ sơ thời gian chạy
    TP->>Risk: Đánh giá bối cảnh giao dịch

    alt Bị quy tắc rủi ro từ chối
        Risk-->>TP: REJECT + lý do
        TP->>Hist: Đánh dấu DECLINED
        TP-->>API: Bị từ chối
        API-->>Ch: Phản hồi
    end
```

**Lát cắt 11-B - Nhánh được phép: xử lý với nhà cung cấp thanh toán.** Tương ứng các bước 12-16 trong sơ đồ tổng quan.

```mermaid
sequenceDiagram
    participant TP as Bộ điều phối giao dịch
    participant Risk as Bộ xử lý rủi ro
    participant Pay as Bộ kết nối thanh toán
    participant PSP as MPGS/NAPAS/Tổ chức thanh toán

    Risk-->>TP: ALLOW/WARN + ràng buộc tuyến
    TP->>Pay: Cấp phép/xác minh/thanh toán (AUTHORIZE/VERIFY/PAY)
    Pay->>PSP: Yêu cầu riêng theo nhà cung cấp
    PSP-->>Pay: Phản hồi của nhà cung cấp
    Pay-->>TP: Kết quả chuẩn hóa
```

**Lát cắt 11-C - Ghi sổ, phát sự kiện và trả phản hồi.** Tương ứng các bước 17-20 trong sơ đồ tổng quan.

```mermaid
sequenceDiagram
    participant Ch as Kênh/Thiết bị đầu cuối
    participant API as Cổng API/Thiết bị
    participant TP as Bộ điều phối giao dịch
    participant Hist as Sổ cái giao dịch
    participant Event as Luồng sự kiện

    TP->>Hist: Lưu tham chiếu nhà cung cấp + trạng thái
    TP->>Event: Phát sự kiện PaymentResult (Publish)
    TP-->>API: Phản hồi chuẩn hóa
    API-->>Ch: Phản hồi
```

## 11.1. Yêu cầu chuẩn hóa (Canonical Request)

**[Đề xuất kỹ thuật]** Một mô hình chuẩn hóa (canonical model) giúp kênh không phụ thuộc API của từng cổng thanh toán. Mẫu JSON sau không phải hợp đồng API của MPGS/NAPAS:

```json
{
  "requestId": "req_20260729_000001",
  "idempotencyKey": "gate-A12-device-seq-99128",
  "merchantId": "metro_operator_01",
  "serviceId": "metro_line_2A",
  "terminalId": "gate_CATLINH_IN_03",
  "operation": "AUTHORIZE",
  "amount": 1000,
  "currency": "VND",
  "paymentInstrumentRef": "tok_merchant_scoped_xxx",
  "transit": {
    "mode": "TRAIN",
    "eventType": "TAP_IN",
    "stationId": "CAT_LINH",
    "journeyId": "jrn_xxx",
    "aggregationId": "agg_xxx"
  }
}
```

---

# PHẦN III - ĐƠN VỊ CHẤP NHẬN THANH TOÁN (MERCHANT), ĐỊNH TUYẾN, RỦI RO VÀ THƯƠNG MẠI ĐIỆN TỬ

# 12. Mô hình dữ liệu đơn vị chấp nhận thanh toán (Merchant Data Model): MID, TID, MCC và mã dịch vụ (Service ID)

**[Theo PDF] Nguồn:** tr. 15-16 cho các trường hồ sơ đơn vị chấp nhận thanh toán, hồ sơ tổ chức thanh toán, nhà cung cấp dịch vụ, MID, TID, MCC, mã dịch vụ (Service ID) và hồ sơ định tuyến.

**[Đề xuất kỹ thuật dựa trên PDF tr. 16]** PDF không quy định thực thể-quan hệ (Entity-Relationship, ER), bội số quan hệ, `device_id` hoặc `version`. PDF cũng chưa tách rõ `SERVICE_PROVIDER` và `SERVICE`; các quan hệ `SERVICE`-`TERMINAL` và `MID`-`TERMINAL` phải được xác nhận trong tài liệu yêu cầu.

```mermaid
erDiagram
    MERCHANT ||--o{ ACQUIRING_PROFILE : has
    ACQUIRING_PROFILE ||--o{ MID : contains
    MERCHANT ||--o{ SERVICE_PROVIDER : manages
    SERVICE_PROVIDER ||--o{ SERVICE : provides
    SERVICE ||--o{ TERMINAL : uses
    MID ||--o{ TERMINAL : assigned_to
    SERVICE ||--o{ ROUTING_PROFILE : uses
    ROUTING_PROFILE }o--o{ MID : routes_to

    MERCHANT {
      string merchant_id
      string name
      string status
    }
    ACQUIRING_PROFILE {
      string acquirer_id
      string contract_id
      string gateway
      string pricing_profile_id
    }
    MID {
      string mid
      string mcc
      string currency
      string card_scheme
    }
    SERVICE {
      string service_id
      string service_name
      string mcc
    }
    TERMINAL {
      string tid
      string location
      string device_id
    }
    ROUTING_PROFILE {
      string routing_id
      string strategy
      int version
    }
```

**[Theo PDF, tr. 16] Quy tắc quan trọng:** Service ID và MID dùng cho định tuyến phải có cùng MCC.

## 12.1. Sai lầm thường gặp

**[Đề xuất kỹ thuật]**

- Dùng một MID cho mọi dịch vụ dù hợp đồng/tổ chức thanh toán không cho phép;
- Ghi cứng (hard-code) MID trong mã nguồn;
- Không quản lý phiên bản hồ sơ định tuyến (routing profile);
- Dùng TID như mã thiết bị (device ID) duy nhất trong khi thiết bị đầu cuối có thể được thay phần cứng;
- Cho ứng dụng khách tự truyền `merchantId` và tin tưởng tuyệt đối, gây truy cập chéo khách thuê (cross-tenant access).

---

# 13. Bộ xử lý định tuyến (Routing Engine)

**[Theo PDF] Nguồn:** tr. 16, 20, 26 và 29.

Tài liệu nêu hai chiến lược cơ bản:

- **Luân phiên (Round Robin):** luân phiên giữa các MID phù hợp;
- **Đầu danh sách/ưu tiên (First-in-list/Priority):** dùng tuyến ưu tiên cho tới khi chạm ngưỡng sản lượng/số giao dịch/phí (volume/transaction-count/fee threshold), sau đó chuyển sang tuyến khác.

**[Theo PDF, tr. 29]** Tài liệu còn ghi rằng cùng một nhà cung cấp dịch vụ nên được xử lý bằng cùng MID cho từng tổ chức thẻ. Cần xác nhận lại quy tắc này với khách hàng vì câu trong PDF chưa nêu rõ phạm vi và ngoại lệ.

**[Đề xuất kỹ thuật]** Các bộ lọc trạng thái, loại tiền, thao tác, tình trạng bộ kết nối, bộ ngắt mạch, ràng buộc rủi ro và ghi nhận quyết định trong sơ đồ sau không được PDF quy định.

```mermaid
flowchart TD
    A[Nhận giao dịch<br/>Transaction] --> B[Xác định Service ID + loại thẻ + tiền tệ]
    B --> C{Nội địa hay quốc tế?}
    C -->|Nội địa| D[Chọn NAPAS/tuyến nội địa]
    C -->|Quốc tế| E[Chọn MPGS/tuyến quốc tế khác]
    D --> F[Lọc MID cùng MCC và đang ACTIVE]
    E --> F
    F --> G[Lọc theo tổ chức thẻ/tiền tệ/thao tác]
    G --> H[Lọc theo tình trạng bộ kết nối/bộ ngắt mạch]
    H --> I[Áp dụng ràng buộc tuyến từ rủi ro]
    I --> J{Chiến lược định tuyến}
    J -->|Luân phiên - Round Robin| K[Chọn tuyến kế tiếp]
    J -->|Ưu tiên/ngưỡng - Priority/Threshold| L[Chọn tuyến ưu tiên còn hạn mức]
    K --> M[Khóa/ghi quyết định định tuyến]
    L --> M
    M --> N[Gọi cổng thanh toán]
```

## 13.1. Sơ đồ hóa mã giả tham khảo (Pseudocode Flow)

**[Đề xuất kỹ thuật]** Sơ đồ sau minh họa mã giả thiết kế, không phải thuật toán được PDF quy định. Tên biến và mã kết quả được giữ trong ngoặc để đội phát triển đối chiếu khi lập trình:

```mermaid
flowchart TD
    START(["Bắt đầu"]) --> LOAD["Đọc danh sách tuyến<br/>(routes)"]
    LOAD --> ACTIVE["Lọc tuyến đang hoạt động<br/>(active)"]
    ACTIVE --> MCC["Lọc tuyến có MCC trùng dịch vụ<br/>(route.mcc == service.mcc)"]
    MCC --> SUPPORT["Lọc tuyến hỗ trợ tổ chức thẻ,<br/>tiền tệ và thao tác<br/>(cardScheme, currency, operation)"]
    SUPPORT --> HEALTH["Lọc bộ kết nối không ở trạng thái<br/>mạch hở (OPEN_CIRCUIT)"]
    HEALTH --> RISK["Lọc theo ràng buộc rủi ro<br/>(riskConstraints)"]
    RISK --> EMPTY{"Còn tuyến phù hợp?"}

    EMPTY -->|Không| NO_ROUTE["Trả mã không có tuyến phù hợp<br/>(NO_ELIGIBLE_ROUTE)"]
    NO_ROUTE --> STOP(["Kết thúc"])

    EMPTY -->|Có| SELECT["Chọn tuyến theo chiến lược và<br/>bối cảnh giao dịch<br/>(strategy.select, transactionContext)"]
    SELECT --> RECORD["Ghi quyết định định tuyến:<br/>giao dịch, tuyến, phiên bản hồ sơ<br/>(transactionId, route, profileVersion)"]
    RECORD --> RETURN["Trả tuyến đã chọn<br/>(route)"]
    RETURN --> STOP
```

## 13.2. Định tuyến (routing) không chỉ tối ưu phí

**[Đề xuất kỹ thuật]** Điểm đánh giá (score) nên cân bằng:

- Tỷ lệ thành công (success rate);
- Độ trễ (latency);
- Phí xử lý (processing fee);
- Mức phủ tổ chức thẻ/loại thẻ (scheme/card coverage);
- Tình trạng nhà cung cấp (provider health);
- Cam kết sản lượng hợp đồng (contract volume commitment);
- Hồ sơ rủi ro/gian lận (risk/fraud profile);
- Chất lượng đối soát (reconciliation quality).

**[Đề xuất kỹ thuật]** Không nên tự động chuyển dự phòng (fallback) sang cổng thanh toán khác khi giao dịch đầu tiên có trạng thái `UNKNOWN`; việc này có thể gây thu tiền trùng (double charge). Trước hết phải truy vấn trạng thái hoặc đợi thông báo gọi lại/đối soát.

---

# 14. Bộ xử lý rủi ro (Risk Engine)

**[Theo PDF] Nguồn:** tr. 20-21 và 30.

**[Diễn giải]** Sơ đồ sau tổng hợp các nhóm quy tắc. PDF tr. 30 chỉ nêu kết quả cho qua/từ chối/cảnh báo; xem xét thủ công, ràng buộc tuyến và `REQUIRE_ACTION` là **[Đề xuất kỹ thuật]**.

```mermaid
flowchart LR
    TX[Bối cảnh giao dịch<br/>Transaction Context]
    LIST[Danh sách tích cực/tiêu cực<br/>Positive/Negative Lists]
    VEL[Bộ đếm tần suất<br/>Velocity Counters]
    AUTH[Xác thực 3DS/người thanh toán<br/>Payer Authentication]
    GEO[Quy tắc BIN/IP/quốc gia<br/>Country Rules]
    CUSTOM[Quy tắc đơn vị chấp nhận thanh toán tùy chỉnh<br/>Custom Merchant Rules]
    ENGINE[Bộ xử lý quy tắc rủi ro<br/>Risk Rule Engine]
    RESULT{Quyết định<br/>Decision}

    TX --> ENGINE
    LIST --> ENGINE
    VEL --> ENGINE
    AUTH --> ENGINE
    GEO --> ENGINE
    CUSTOM --> ENGINE
    ENGINE --> RESULT
    RESULT -->|ALLOW| A[Tiếp tục]
    RESULT -->|WARN/REVIEW| W[Tiếp tục + gắn cờ]
    RESULT -->|REJECT| R[Dừng]
    RESULT -->|REQUIRE_ACTION| X[3DS / ràng buộc tuyến / xem xét thủ công]
```

## 14.1. Các nhóm quy tắc (rule categories) trong PDF

- Quy tắc quản lý hồ sơ (Profile Management Rule);
- Quy tắc quản lý tài khoản (Account Management Rule);
- Danh sách tốt theo thẻ/BIN/email/số di động (good list);
- Danh sách xấu theo thẻ/BIN/email/quốc gia/IP và danh sách BIN được chấp thuận theo đơn vị chấp nhận thanh toán (bad/approved list);
- Điều kiện quốc gia không chấp nhận/không xác định kết hợp 3DS chưa xác thực đầy đủ; PDF tr. 30 nêu chỉ báo Thương mại điện tử (Electronic Commerce Indicator, ECI) `02` hoặc `05`;
- Số lượng giao dịch hàng ngày/tuần/tháng trong 24 giờ, 7 ngày và 30 ngày;
- Số tiền chi tiêu hàng ngày/tuần/tháng trong 24 giờ, 7 ngày và 30 ngày;
- Ngưỡng riêng của đơn vị chấp nhận thanh toán (merchant-specific threshold);
- Phát hiện thay đổi (Change-Detection Velocity);
- Xác thực người thanh toán (Payer Authentication);
- Quy tắc tùy chỉnh (Custom Rules).

## 14.2. Mẫu đối tượng quy tắc (rule object)

**[Đề xuất kỹ thuật]** Mẫu JSON sau không phải lược đồ do PDF quy định:

```json
{
  "ruleId": "risk_velocity_card_daily_v3",
  "scope": {
    "merchantId": "metro_operator_01",
    "serviceId": "metro_line_2A"
  },
  "condition": {
    "metric": "CARD_TX_COUNT_24H",
    "operator": ">",
    "value": 20
  },
  "action": "REJECT",
  "effectiveFrom": "2026-08-01T00:00:00+07:00",
  "version": 3
}
```

**[Đề xuất kỹ thuật]** Quyết định rủi ro (risk decision) phải lưu `rule_id`, `version`, dấu vân tay đầu vào (input fingerprint) và kết quả để tra soát.

---

# 15. Bộ kết nối thanh toán (Payment Connector), tính không tạo trùng khi gọi lặp (Idempotency) và trạng thái `UNKNOWN`

**[Theo PDF] Căn cứ giới hạn:** tr. 15-16 có tùy chọn bắt buộc tham chiếu giao dịch/đơn hàng duy nhất; tr. 31 liệt kê kết nối MPGS, NAPAS, cổng quốc tế, ví và thông điệp ISO; tr. 35-36 có thông báo gọi lại và các API truy xuất, hủy, hoàn tiền. PDF không định nghĩa thuật toán quá thời gian chờ, tính không tạo trùng khi gọi lặp (idempotency) hay máy trạng thái `UNKNOWN`.

**[Đề xuất kỹ thuật]** Toàn bộ thiết kế trong mục 15.1-15.2 phải được hiểu là mẫu tham khảo và phải đối chiếu tài liệu API thực tế của nhà cung cấp.

## 15.1. Vì sao cần bộ chuyển đổi (adapter)?

MPGS, NAPAS và từng tổ chức thanh toán có thể trả trường dữ liệu/mã phản hồi khác nhau. Bộ điều phối giao dịch (Transaction Orchestrator) chỉ nên nhận kết quả chuẩn hóa (canonical result):

```json
{
  "status": "AUTHORIZED",
  "provider": "MPGS",
  "providerTransactionId": "txn_provider_123",
  "approvalCode": "A12345",
  "responseCode": "00",
  "responseCategory": "APPROVED",
  "authorizedAmount": 1000
}
```

## 15.2. Quá thời gian chờ (timeout) không đồng nghĩa thất bại

**[Đề xuất kỹ thuật]** Sơ đồ dưới đây là vòng đời kỹ thuật tại bộ kết nối (`ProviderPaymentLifecycle`), được tổng hợp từ một hoặc nhiều lần gọi nhà cung cấp (`PaymentAttempt`); đây **không phải** máy trạng thái của lệnh thanh toán (`PaymentOrder`) ở mục 36. Cấp phép, ghi nhận thu tiền, hủy và hoàn tiền có thể là các lần gọi riêng nhưng được ghép vào cùng vòng đời tích hợp.

```mermaid
stateDiagram-v2
    direction TB

    state "GỬI YÊU CẦU<br/>(SENT)" as SENT
    state "THÀNH CÔNG<br/>(APPROVED)" as APPROVED
    state "TỪ CHỐI<br/>(DECLINED)" as DECLINED
    state "BẤT ĐỊNH<br/>(UNKNOWN)" as UNKNOWN
    state "CHỜ HỦY<br/>(REVERSAL_PENDING)" as REVERSAL_PENDING
    state "ĐÃ HỦY<br/>(REVERSED)" as REVERSED
    state "ĐÃ HỦY TRƯỚC BÙ TRỬ<br/>(VOIDED)" as VOIDED
    state "ĐÃ THU TIỀN<br/>(CAPTURED)" as CAPTURED
    state "ĐÃ HOÀN TIỀN<br/>(REFUNDED)" as REFUNDED

    [*] --> SENT: Gửi yêu cầu (MPGS/NAPAS)

    SENT --> APPROVED: Nhà cung cấp xác nhận cấp phép được chấp thuận
    SENT --> DECLINED: Nhà cung cấp xác nhận từ chối
    SENT --> UNKNOWN: Mất kết nối / Quá thời gian chờ

    UNKNOWN --> APPROVED: Tra soát/thông báo gọi ngược (inquiry/callback) xác nhận cấp phép gốc được chấp thuận
    UNKNOWN --> DECLINED: Tra soát/thông báo gọi ngược (inquiry/callback) xác nhận yêu cầu gốc bị từ chối
    UNKNOWN --> UNKNOWN: NOT_FOUND hoặc chưa có kết luận; tiếp tục tra soát
    UNKNOWN --> REVERSAL_PENDING: Có khả năng cấp phép tồn tại và quy tắc nhà cung cấp cho phép đảo

    REVERSAL_PENDING --> REVERSED: Đảo yêu cầu cấp phép thành công (REVERSAL)

    APPROVED --> CAPTURED: Ghi nhận thu tiền thành công (CAPTURE)
    APPROVED --> VOIDED: Hủy trước bù trừ theo API nhà cung cấp (VOID)
    APPROVED --> REVERSAL_PENDING: Nghiệp vụ yêu cầu đảo cấp phép
    CAPTURED --> REFUNDED: Hoàn tiền sau khi đã ghi nhận thu tiền (REFUND)
```

Khi yêu cầu quá thời gian chờ:

1. Không gửi lại mù với mã giao dịch (transaction ID) mới;
2. Dùng khóa idempotency và mã giao dịch của nhà cung cấp (provider transaction ID);
3. Gọi API truy xuất/truy vấn trạng thái (retrieve/inquiry) nếu cổng thanh toán hỗ trợ;
4. Chờ webhook/thông báo gọi lại (callback) trong cửa sổ hợp lý;
5. Không chuyển `NOT_FOUND` thành `DECLINED` nếu nhà cung cấp không xác nhận rõ yêu cầu gốc bị từ chối;
6. Nếu có khả năng cấp phép đã thành công nhưng nghiệp vụ đã hủy, chỉ gửi `REVERSAL`/`VOID` khi đúng vòng đời và quy tắc API của nhà cung cấp.

---

# 16. Các mô hình tích hợp thương mại điện tử MPGS (MPGS E-commerce Integration Models)

**[Theo PDF] Nguồn:** tr. 35-36. Tr. 34 chỉ là trang mục lục của phần MPGS.

| Mô hình (Model) | Ai thu dữ liệu thẻ? | Phạm vi PCI DSS tương đối | Mức kiểm soát giao diện người dùng (User Interface, UI) |
|---|---|---:|---:|
| Trang thanh toán do MPGS cung cấp (Hosted Checkout) | Trang thanh toán do MPGS lưu trữ | Thấp hơn | Thấp |
| Phiên thanh toán do MPGS lưu trữ (Hosted Session) | Trình duyệt/ứng dụng cập nhật dữ liệu thẻ vào phiên MPGS | Trung bình | Cao hơn |
| Thanh toán trực tiếp (Direct Payment) | Đơn vị chấp nhận thanh toán/MPMS trực tiếp nhận dữ liệu thẻ | Cao | Cao nhất |

**[Diễn giải]** PDF tr. 35-36 xác nhận cách thu thập dữ liệu và API tương ứng. Hai cột phạm vi PCI DSS và mức kiểm soát UI là so sánh tương đối; phạm vi thực tế phải được đánh giá theo luồng tích hợp và PCI DSS hiện hành.

**[Đề xuất kỹ thuật]** Cây quyết định sau không phải tiêu chí bắt buộc trong PDF:

```mermaid
flowchart TB
    A[Chọn mô hình tích hợp<br/>Integration Model]
    A --> B{Có cần tự kiểm soát toàn bộ biểu mẫu thanh toán?}
    B -->|Không| C[Trang thanh toán do MPGS cung cấp<br/>Hosted Checkout]
    B -->|Có| D{Đã đạt và vận hành PCI DSS phù hợp?}
    D -->|Chưa| E[Phiên thanh toán do MPGS lưu trữ<br/>Hosted Session]
    D -->|Có| F[Thanh toán trực tiếp<br/>Direct Payment]
```

**[Đề xuất kỹ thuật] Khuyến nghị cho đội mới:** bắt đầu bằng trang thanh toán do MPGS cung cấp (Hosted Checkout) hoặc phiên thanh toán do MPGS lưu trữ (Hosted Session) để giảm dữ liệu thẻ đi qua hệ thống đơn vị chấp nhận thanh toán. Chỉ dùng thanh toán trực tiếp (Direct Payment) khi có lý do nghiệp vụ và năng lực PCI DSS rõ ràng. PDF tr. 35 nêu phương án cân nhắc Hosted Session rồi chuyển sang Direct Payment sau khi đạt PCI DSS.

---

# 17. Luồng xác thực ba miền (3-D Secure, 3DS) và xác minh thẻ (Verify Card Flow)

**[Theo PDF] Nguồn:** tr. 37-38. Luồng gốc kết thúc ở bước `VERIFY`; không bao gồm bước `AUTHORIZE`/`PAY`.

```mermaid
sequenceDiagram
    autonumber
    participant U as Chủ thẻ
    participant UI as Trang web/Ứng dụng
    participant M as MPMS
    participant G as MPGS
    participant DS as Máy chủ thư mục 3DS
    participant ACS as ACS của ngân hàng phát hành

    U->>UI: Mở ứng dụng, chọn thêm thẻ
    UI->>M: Yêu cầu mở phiên mới
    M->>G: Yêu cầu API CREATE_SESSION
    G-->>M: Phản hồi API CREATE_SESSION
    M-->>UI: Phản hồi mở phiên
    U->>UI: Nhập thông tin thẻ
    UI->>G: Yêu cầu API UPDATE_SESSION
    G-->>UI: Phản hồi API UPDATE_SESSION
    UI->>M: Đồng bộ kết quả cập nhật phiên
    M->>G: Yêu cầu API INITIATE_AUTHENTICATION
    G->>DS: Kiểm tra dải BIN có hỗ trợ 3DS
    DS-->>G: Kết quả kiểm tra
    G-->>M: Phản hồi API INITIATE_AUTHENTICATION + URL phương thức 3DS của ACS
    M-->>UI: Chuyển tiếp ACS 3DS Method URL
    UI->>ACS: Trình duyệt/ứng dụng tương tác trực tiếp với ACS
    UI->>M: Thông báo hoàn tất lời gọi 3DS Method URL

    M->>G: Yêu cầu API AUTHENTICATE_PAYER
    G->>DS: Khởi tạo xác thực chủ thẻ
    DS->>ACS: Chuyển yêu cầu xác thực
    ACS-->>DS: Kết quả/phương thức xác thực
    DS-->>G: Kết quả xác thực
    G-->>M: Phản hồi API AUTHENTICATE_PAYER

    alt Xác thực không tương tác (Frictionless)
        M-->>UI: Thông báo kết quả xác thực, chuyển về trang thanh toán
    else Xác thực có thử thách (Challenge)
        M-->>UI: Chuyển tới trang/dữ liệu thử thách
        UI->>ACS: Thực hiện OTP/phương thức xác thực khác
        ACS-->>UI: Kết quả thử thách
        UI->>M: Đồng bộ dữ liệu xác thực
    end

    alt Xác thực thất bại
        M-->>UI: Dừng quy trình
    else Xác thực thành công
        M->>G: Yêu cầu API VERIFY
        G->>ACS: Xác minh thông tin thẻ với ngân hàng phát hành
        ACS-->>G: Kết quả xác minh
        G-->>M: Phản hồi API VERIFY
        alt Xác minh thất bại
            M-->>UI: Thông báo và dừng
        else Xác minh thành công
            M-->>UI: Thông báo kết quả và lưu 8 số đầu, 4 số cuối (First 8/Last 4) và PAR theo phạm vi được phép
        end
    end
```

**[Diễn giải]** Sau khi xác minh thẻ thành công, nghiệp vụ có thể khởi tạo `AUTHORIZE` hoặc `PAY` theo mô hình tích hợp ở PDF tr. 35-36; đó là luồng tiếp theo, không phải bước trong sơ đồ mẫu tr. 37-38.

---

# 18. Xử lý tài chính (Financial Processing), đối soát (Reconciliation) và quyết toán (Settlement)

**[Theo PDF] Nguồn:** tr. 23-24 và 32.

**[Diễn giải]** PDF tr. 32 nêu trao đổi tệp đối soát hàng ngày qua Giao thức truyền tệp an toàn qua SSH (SSH File Transfer Protocol, SFTP), hai phía sai lệch và bốn tổ hợp khớp/không khớp với đã/chưa quyết toán.

**[Đề xuất kỹ thuật]** Khóa ghép `providerRef`/mã đơn hàng/số tiền/ngày trong sơ đồ sau là gợi ý thiết kế, không phải quy tắc được PDF quy định.

```mermaid
sequenceDiagram
    autonumber
    participant Tx as Sổ cái giao dịch
    participant Acq as Tệp tổ chức/Cổng thanh toán
    participant Rec as Bộ xử lý đối soát
    participant Fin as Bộ xử lý tài chính
    participant Ops as Cổng vận hành

    Tx->>Rec: Bản ghi giao dịch nội bộ
    Acq->>Rec: Tệp đối soát/quyết toán hàng ngày qua SFTP
    Rec->>Rec: Ghép theo providerRef/đơn hàng/số tiền/ngày

    alt Khớp và đã quyết toán
        Rec->>Fin: Đánh dấu MATCHED_SETTLED
    else Khớp nhưng chưa quyết toán
        Rec->>Fin: Đánh dấu MATCHED_UNSETTLED
    else Không khớp nhưng đã quyết toán
        Rec->>Fin: Đánh dấu UNMATCHED_SETTLED
        Rec->>Ops: Ngoại lệ + phía thiếu bản ghi
    else Không khớp và chưa quyết toán
        Rec->>Fin: Đánh dấu UNMATCHED_UNSETTLED
        Rec->>Ops: Ngoại lệ + phía thiếu bản ghi
    end

    Fin->>Fin: Tính phí, hoa hồng và khoản phải trả đơn vị chấp nhận thanh toán
    Fin-->>Ops: Báo cáo đối soát/quyết toán
```

**[Theo PDF, tr. 32]** Tệp sai lệch cần phân biệt hai phía: đơn vị chấp nhận thanh toán có bản ghi nhưng tổ chức thanh toán không có, và tổ chức thanh toán có bản ghi nhưng đơn vị chấp nhận thanh toán không có.

## 18.1. Công thức trong tài liệu

- Số tiền giao dịch của đơn vị chấp nhận thanh toán (merchant transaction amount) = số tiền quyết toán đơn vị chấp nhận thanh toán nhận + phí xử lý đơn vị chấp nhận thanh toán trả cho tổ chức thanh toán.
- Số tiền giao dịch dịch vụ (service transaction amount) = số tiền quyết toán nhà cung cấp dịch vụ nhận + phí xử lý nhà cung cấp dịch vụ trả cho đơn vị chấp nhận thanh toán.
- Doanh thu chênh lệch = phí xử lý thu từ nhà cung cấp dịch vụ - phí xử lý trả cho tổ chức thanh toán.

**[Đề xuất kỹ thuật]** Không chỉ lưu số dư cuối. Dùng bút toán sổ cái bất biến (immutable ledger entry) để giải thích từng khoản. Ví dụ sau minh họa sổ sách của đơn vị vận hành ghi nhận doanh thu gộp và phí tổ chức thanh toán riêng; phải được bộ phận kế toán phê duyệt theo đúng ghi chú tại PDF tr. 32:

| Loại bút toán | Tài khoản kỹ thuật | Diễn giải | Số tiền minh họa (VND) |
|---|---|---|---:|
| Nợ (`DEBIT`) | `passenger_receivable` | Khoản phải thu hành khách | 32.000 |
| Có (`CREDIT`) | `merchant_fare_revenue` | Doanh thu giá vé của đơn vị chấp nhận thanh toán | 32.000 |
| Nợ (`DEBIT`) | `acquirer_fee_expense` | Chi phí trả tổ chức thanh toán | 1.200 |
| Có (`CREDIT`) | `acquirer_fee_payable` | Khoản phí phải trả tổ chức thanh toán | 1.200 |

---

# PHẦN IV - THANH TOÁN VẬN TẢI CÔNG CỘNG (TRANSIT PAYMENT) CHO XE BUÝT/TÀU ĐIỆN ĐÔ THỊ (BUS/METRO)

# 19. Các đối tượng nghiệp vụ vận tải (transit business objects)

**[Đề xuất kỹ thuật dựa trên PDF, tr. 48-51 và 54-65]** PDF mô tả chức năng và luồng nhưng không định nghĩa mô hình miền chính thức. Bảng dưới đây là cách chuẩn hóa để đội phát triển trao đổi thống nhất:

| Đối tượng | Ý nghĩa |
|---|---|
| Sự kiện chạm thẻ (Tap Event) | Một lần thẻ hoặc thiết bị thanh toán chạm máy xác thực/cổng kiểm soát (validator/gate) |
| Hành trình (Journey) | Một lượt đi; với metro thường được ghép từ chạm vào/chạm ra (tap-in/tap-out), còn chạm ra của xe buýt có thể không bắt buộc |
| Kết quả tính giá vé (Fare Calculation) | Kết quả áp dụng quy tắc giá cho một hành trình |
| Chu kỳ gom giao dịch (Aggregation Cycle) | Nhóm một hoặc nhiều hành trình để thu tiền một lần |
| Khoản nợ (Debt) | Giá vé đã phát sinh nhưng chưa thu được |
| Mục danh sách chặn (Deny List Entry) | Bản ghi ngăn một tài khoản thanh toán tiếp tục được chấp nhận tại thiết bị đầu cuối |
| Lần thử thu hồi nợ (Debt Recovery Attempt) | Một lần gửi yêu cầu thu khoản nợ |
| Yêu cầu chia sẻ trách nhiệm (FRR/SLL Claim) | Bản ghi yêu cầu xử lý trách nhiệm tài chính theo quy tắc của tổ chức thẻ |
| Hồ sơ thiết bị đầu cuối (Terminal Profile) | Hồ sơ EMV, vận tải, phiên bản danh sách chặn và phiên bản ứng dụng của thiết bị |

Không được dùng một luồng duy nhất cho mọi mô hình. Giá vé biết trước và giá vé gom có thời điểm cấp phép khác nhau; chỉ tạo nợ khi hành khách đã sử dụng dịch vụ hoặc đã phát sinh giá vé chưa thu.

```mermaid
flowchart TD
    TAP["Chạm thẻ<br/>Tap"] --> LOCAL{"Kiểm tra cục bộ đạt?"}
    LOCAL -->|Không| REJECT["Từ chối lượt đi<br/>Không tạo nợ nếu chưa dùng dịch vụ"]
    LOCAL -->|Có| MODEL{"Mô hình thanh toán"}
    MODEL --> KNOWN["Giá vé biết trước<br/>Known Fare"]
    MODEL --> AGG["Giá vé gom<br/>Aggregated Fare"]
    KNOWN --> KNOWNPAY["AUTHORIZE rồi CAPTURE số tiền thực tế<br/>Thời điểm phụ thuộc thời gian thực/trì hoãn (real-time/deferred)"]
    AGG --> INITIAL["Mastercard: AUTHORIZE danh nghĩa<br/>Visa: VERIFY 0 đồng"]
    INITIAL --> JOURNEYS["Gom một hoặc nhiều hành trình"]
    JOURNEYS --> FINALPAY["Mastercard: CAPTURE tổng<br/>Visa: AUTHORIZE rồi CAPTURE tổng"]
    KNOWNPAY --> RESULT{"Kết quả thu tiền"}
    FINALPAY --> RESULT
    RESULT -->|Thành công| CLOSED["Đã trả/đóng chu kỳ<br/>Paid/Closed"]
    RESULT -->|Thất bại đã xác nhận| OWED{"Đã phát sinh giá vé?"}
    OWED -->|Không| REJECT
    OWED -->|Có| DEBT["Tạo khoản nợ<br/>Debt"]
    DEBT --> CLASSIFY{"Mã phản hồi cho phép chặn?"}
    CLASSIFY -->|Có| DENY["Cập nhật danh sách chặn<br/>Deny List"]
    CLASSIFY -->|Không hoặc lỗi kỹ thuật| RECOVERY["Điều tra/thử thu hồi an toàn<br/>Debt Recovery"]
    DENY --> RECOVERY
```

---

# 20. Giá vé biết trước (Known Fare) và giá vé gom (Aggregated Fare)

## 20.1. Giá vé biết trước (Known Fare)

**[Diễn giải từ PDF, tr. 54-56, 68-77 và 100-110]** Giá đã được xác định tại thời điểm chạm hoặc thanh toán. Mastercard gọi nhóm luồng này là **chấp nhận như giao dịch bán lẻ (Retail-Like Acceptance)**; Visa dùng **giao dịch giá vé biết trước (Known Fare Transaction - KFT)**.

Hai biến thể có thứ tự khác nhau:

```mermaid
flowchart TD
    TAP[Hành khách chạm thẻ] --> LOCAL[Kiểm tra cục bộ]
    LOCAL --> MODE{Cách cấp phép}

    MODE -->|Thời gian thực| RT_AUTH[AUTHORIZE số tiền thực tế]
    RT_AUTH --> RT_RESULT{Được duyệt?}
    RT_RESULT -->|Không| RT_REJECT[Từ chối lượt đi<br/>Không tạo nợ nếu chưa dùng dịch vụ]
    RT_RESULT -->|Có| RT_CAPTURE[CAPTURE số tiền thực tế]
    RT_CAPTURE --> RT_ALLOW[Cho phép hành khách đi]

    MODE -->|Trì hoãn| DF_ALLOW[Cho phép hành khách đi sau<br/>kiểm tra cục bộ]
    DF_ALLOW --> DF_AUTH[Hệ thống hậu kiểm gửi<br/>AUTHORIZE số tiền thực tế]
    DF_AUTH --> DF_RESULT{Được duyệt?}
    DF_RESULT -->|Có| DF_CAPTURE[CAPTURE số tiền thực tế]
    DF_RESULT -->|Không| DF_DEBT[Tạo khoản phải thu vì<br/>dịch vụ đã được sử dụng]
```

Nếu cấp phép thời gian thực bị từ chối trước khi hành khách đi thì không có khoản nợ giá vé. Nếu cấp phép trì hoãn bị từ chối sau khi đã cho đi thì mới phát sinh khoản phải thu.

## 20.2. Giá vé gom (Aggregated Fare)

**[Diễn giải từ PDF, tr. 57-61, 78-83, 111-117, 134-142 và 161-169]** Giá vé được cộng dồn qua một hoặc nhiều hành trình rồi mới thu:

```mermaid
flowchart TD
    TAP[Hành khách chạm thẻ] --> LOCAL[Kiểm tra cục bộ]
    LOCAL --> ALLOW[Cho phép hành khách đi]
    ALLOW --> SCHEME{Mô hình tổ chức thẻ}

    SCHEME -->|Mastercard PAYG| MC_INITIAL[AUTHORIZE số tiền danh nghĩa<br/>theo kiểu trì hoãn]
    SCHEME -->|Visa MTT| VISA_INITIAL[VERIFY 0 đồng<br/>theo kiểu trì hoãn]

    MC_INITIAL --> JOURNEY[Chạm ra, tính giá và<br/>gom thêm hành trình nếu có]
    VISA_INITIAL --> JOURNEY
    JOURNEY --> CLOSE[Đóng chu kỳ gom]
    CLOSE --> FINAL{Mô hình tổ chức thẻ}
    FINAL -->|Mastercard PAYG| MC_CAPTURE[CAPTURE tổng tiền]
    FINAL -->|Visa MTT| VISA_AUTH[AUTHORIZE tổng tiền]
    VISA_AUTH --> VISA_CAPTURE[CAPTURE tổng tiền<br/>sau khi cấp phép thành công]
```

Mastercard gọi mô hình này là **trả tiền theo lượt đi (Pay As You Go - PAYG)**; Visa dùng **giao dịch di chuyển và vận tải (Mobility & Transport Transaction - MTT)**.

---

# 21. Xe buýt và metro khác nhau như thế nào?

**[Diễn giải từ PDF, tr. 48, 50, 52 và 58-61]** Bảng này chỉ mô tả xu hướng triển khai trong tài liệu, không phải quy tắc bắt buộc cho mọi dự án:

| Tiêu chí | Xe buýt (Bus) | Tàu điện đô thị (Metro) |
|---|---|---|
| Mẫu chạm (tap pattern) | Có thể chỉ chạm lên hoặc có cả chạm lên/chạm xuống (tap-on/tap-off); tr. 48 ghi chạm ra là tùy chọn | Các luồng trong PDF dùng chạm vào/chạm ra (tap-in/tap-out) |
| Mô hình thanh toán | PDF có Retail-Like/KFT và cả PAYG/MTT | PDF tập trung vào PAYG/MTT |
| Giá vé | Phân hệ giá vé hỗ trợ đồng giá, theo khoảng cách, theo thời gian và nhiều lượt; không mô hình nào được mặc định chỉ dành riêng cho xe buýt | Cũng phải cấu hình theo biểu giá và quy tắc của đơn vị vận hành |
| Thiết bị | Máy xác thực trên xe; ứng dụng xe buýt có thu thập hệ thống định vị toàn cầu (Global Positioning System - GPS) tại tr. 50 | Cổng vào/ra và thiết bị đầu cuối tại ga |
| Quyết định tại cổng | Phụ thuộc mô hình cấp phép thời gian thực/trì hoãn (real-time/deferred) và chính sách của đơn vị vận hành | Quyết định mở cổng ra phụ thuộc chiến lược vận hành, tr. 138 và 141 |

**[Đề xuất kỹ thuật]** Chính sách thiếu chạm vào/chạm ra (missing tap), giá mặc định/tối đa, chuyển tuyến, ngoại lệ và chế độ dự phòng ngoại tuyến (offline fallback) không được PDF định nghĩa đầy đủ; khách hàng phải chốt trước khi lập trình. Không được chọn mô hình thanh toán chỉ dựa trên loại phương tiện.

---

# 22. Mastercard - chấp nhận như giao dịch bán lẻ (Retail-Like Acceptance) với cấp phép thời gian thực (Real-time Authorization)

**[Theo PDF] Nguồn:** tr. 68-72; bối cảnh MPGS chuyển cấp phép tới ngân hàng phát hành ở tr. 53 và 55.

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant T as Thiết bị đầu cuối (Terminal)
    participant F as Quản lý giá vé (Fare Management)
    participant X as Xử lý giao dịch (Transaction Processing)
    participant M as MPGS
    participant I as Ngân hàng phát hành (Issuer)

    P->>T: Chạm thẻ
    T->>T: Kiểm tra hạn thẻ, danh sách chặn và CDA
    T->>F: Tạo yêu cầu chạm/giá vé
    F->>X: Yêu cầu cấp phép giá vé biết trước
    X->>M: AUTHORIZE số tiền thực tế
    M->>I: Yêu cầu cấp phép
    I-->>M: Duyệt hoặc từ chối
    M-->>X: Kết quả cấp phép

    alt Bị từ chối
        X-->>F: Kết quả từ chối đã chuẩn hóa
        F->>F: Xét cập nhật danh sách chặn theo mã phản hồi
        F-->>T: Từ chối lượt đi
        T-->>P: Không cho đi
    else Được duyệt
        X->>M: CAPTURE số tiền thực tế
        M-->>X: Kết quả CAPTURE
        X-->>F: Kết quả giao dịch
        F-->>T: Chấp nhận
        T-->>P: Cho phép đi
    end
```

**[Diễn giải]** Ưu điểm là quyết định lượt đi có kết quả từ ngân hàng phát hành. Đổi lại, độ trễ mạng (network latency) nằm trên đường quyết định và có thể làm chậm việc lên xe hoặc mở cổng.

---

# 23. Cấp phép trì hoãn (Deferred Authorization)

**[Theo PDF] Nguồn:** Mastercard Retail-Like tại tr. 73-77; Visa KFT tại tr. 106-110; quy tắc không chặn do lỗi kỹ thuật tại tr. 188.

- Mastercard kiểm tra hạn thẻ, danh sách chặn cục bộ và xác thực dữ liệu kết hợp (Combined Data Authentication - CDA), tr. 74 và 77.
- Visa KFT kiểm tra hạn thẻ, danh sách chặn cục bộ và xác thực dữ liệu ngoại tuyến (Offline Data Authentication - ODA) bằng xác thực dữ liệu động nhanh (fast Dynamic Data Authentication - fDDA), tr. 107 và 110.
- Cả hai luồng đều cho hành khách đi sau kiểm tra cục bộ rồi mới gửi cấp phép số tiền thực tế; sau cấp phép thành công mới xử lý `CAPTURE`, tr. 76 và 109.

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant T as Thiết bị đầu cuối (Terminal)
    participant B as Hệ thống hậu kiểm vận tải (Transit Back Office)
    participant G as Cổng thanh toán (Gateway)
    participant I as Ngân hàng phát hành (Issuer)

    P->>T: Chạm thẻ
    T->>T: Kiểm tra hạn thẻ, danh sách chặn và xác thực ngoại tuyến theo tổ chức thẻ

    alt Không đạt kiểm tra cục bộ
        T-->>P: Từ chối ngay
    else Đạt kiểm tra cục bộ
        T-->>P: Chấp nhận/mở cổng
        T->>B: Tải dữ liệu chạm và dữ liệu EMV cần thiết
        B->>G: AUTHORIZE trì hoãn với số tiền thực tế
        G->>I: Yêu cầu cấp phép
        I-->>G: Duyệt hoặc từ chối
        G-->>B: Kết quả

        alt Bị từ chối
            B->>B: Tạo khoản nợ vì dịch vụ đã được sử dụng
            B->>B: Chỉ cập nhật danh sách chặn nếu không phải lỗi kỹ thuật và quy tắc tổ chức thẻ cho phép
        else Được duyệt
            B->>G: CAPTURE giá vé thực tế
            G-->>B: Kết quả CAPTURE
        end
    end
```

**[Theo PDF, tr. 188]** Hệ thống hậu kiểm **nên không** thêm thẻ vào danh sách chặn khi cấp phép bị từ chối vì lý do kỹ thuật. Đây là mức `should not` trong nguồn, không phải câu lệnh cấm tuyệt đối; cách phân loại mã phản hồi vẫn phải theo tài liệu của tổ chức thẻ và tổ chức thanh toán.

---

# 24. Mastercard - trả tiền theo lượt đi cho metro (Pay As You Go, PAYG): chạm vào/chạm ra (Tap-in/Tap-out)

**[Theo PDF] Nguồn:** luồng tổng quan tại tr. 57 và 60; luồng metro chi tiết tại tr. 134-142; quy tắc triển khai tại tr. 191. Không dùng tr. 170 làm căn cứ Mastercard vì trang đó nằm trong chương Visa MTT và là nội dung sao chép nhầm từ PAYG.

Điểm quyết định quan trọng: cổng vào mở sau khi kiểm tra cục bộ đạt; yêu cầu cấp phép số tiền danh nghĩa chạy theo kiểu trì hoãn ở hệ thống hậu kiểm. Phản hồi cấp phép không nằm trên đường mở cổng của lượt chạm hiện tại, tr. 57, 60 và 135-136.

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant IN as Cổng vào (Entry Gate)
    participant OUT as Cổng ra (Exit Gate)
    participant F as Dịch vụ giá vé/hành trình
    participant T as Dịch vụ giao dịch
    participant M as MPGS
    participant I as Ngân hàng phát hành (Issuer)

    P->>IN: Chạm vào
    IN->>IN: Kiểm tra hạn thẻ, danh sách chặn và CDA cục bộ

    alt Không đạt kiểm tra cục bộ
        IN-->>P: Từ chối/không mở cổng
    else Đạt kiểm tra cục bộ
        IN-->>P: Chấp nhận/mở cổng ngay
        IN->>F: Gửi sự kiện TAP_IN
        F->>F: Mở hành trình

        opt Chưa có chu kỳ gom đang hoạt động
            F->>F: Tạo chu kỳ gom và mã gom
            F->>T: Yêu cầu cấp phép danh nghĩa trì hoãn
            T->>M: AUTHORIZE số tiền danh nghĩa
            M->>I: Yêu cầu cấp phép
            I-->>M: Duyệt hoặc từ chối
            M-->>T: Kết quả

            alt Bị từ chối
                T-->>F: Từ chối cấp phép ban đầu
                F->>F: Tạo khoản nợ và cập nhật danh sách chặn theo mã phản hồi
            else Được duyệt
                T-->>F: Ghi nhận cấp phép ban đầu, không đổi hiển thị tại cổng
            end
        end

        P->>OUT: Chạm ra
        OUT->>F: Gửi sự kiện TAP_OUT
        F->>F: Ghép hành trình, tính giá và cộng vào chu kỳ

        alt Chu kỳ gom còn mở
            F-->>OUT: Đóng hành trình, chờ thêm lượt đi
        else Đóng chu kỳ gom
            F->>T: Thu tổng giá vé đã gom
            T->>M: CAPTURE tổng tiền
            M-->>T: Kết quả CAPTURE
            T-->>F: Cập nhật kết quả gom và đóng chu kỳ theo tr. 141
        end
    end
```

**[Theo PDF, tr. 138 và 141]** Quyết định mở hoặc đóng cổng ra còn phụ thuộc trạng thái chạm vào/cấp phép, thẻ nội địa hay xuyên biên giới và chiến lược vận hành của đơn vị vận tải.

## 24.1. Các quy tắc đáng chú ý từ PDF

- **[Theo PDF, tr. 142]** Lần chạm đầu dùng số tiền danh nghĩa (nominal amount) do thị trường/tổ chức thanh toán thống nhất; trường EMV `9F02` nên chứa 0 đối với PAYG.
- **[Theo PDF, tr. 142 và 191]** Chu kỳ Mastercard tối đa 14 ngày từ lần chạm đầu.
- **[Theo PDF, tr. 142 và 191]** Tổng tiền gom không được vượt hạn mức vận tải không tiếp xúc của thị trường để nhận bảo vệ trước truy hoàn (chargeback protection). Tr. 142 gọi đây là hạn mức của phương thức xác minh chủ thẻ áp dụng cho giao dịch vận tải gom (Cardholder Verification Method limit, CVM limit).
- **[Theo PDF, tr. 191]** Hệ thống hậu kiểm phải gửi yêu cầu cập nhật bộ đếm giao dịch ứng dụng (Application Transaction Counter - ATC) với giá trị mới nhất ít nhất một lần sau mỗi 20 lần thẻ được dùng kể từ lần cấp phép hoặc cập nhật ATC gần nhất.
- **[Theo PDF, tr. 142]** Thu hồi nợ và rủi ro chuyến đi đầu tiên (First Ride Risk - FRR) là các phần cần có khi hỗ trợ Mastercard PAYG với cấp phép trì hoãn.

> **[Cần xác nhận]** Tr. 142 ghi mức gom 1.000.000 VND và FRR 50.000 VND cho thị trường Việt Nam tại thời điểm lập tài liệu. Đây không phải hằng số để lập trình; phải xác nhận lại với Mastercard và tổ chức thanh toán trước môi trường sản xuất. Cùng trang lại ghi `transportationMode = URBAN_BUS` trong phần Metro, nên không được sao chép giá trị này vào tích hợp.

---

# 25. Visa - giao dịch di chuyển và vận tải cho metro (Mobility & Transport Transaction, MTT)

**[Theo PDF] Nguồn:** so sánh mô hình tại tr. 57 và 61; luồng Metro chi tiết tại tr. 161-169; thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo (Merchant-Initiated Debt Recovery - MIDR) tại tr. 171-176.

Visa MTT dùng thao tác `VERIFY` với số tiền 0 cho tài khoản thanh toán mới, sau đó gom giá vé. Khi đóng chu kỳ, hệ thống gọi `AUTHORIZE` tổng tiền và chỉ gọi `CAPTURE` sau khi cấp phép thành công, tr. 161, 163 và 168.

Giống Mastercard PAYG, kiểm tra cục bộ quyết định mở cổng trước. `VERIFY` chạy trì hoãn ở hệ thống hậu kiểm; phản hồi thành công chỉ là xác nhận và không đổi hiển thị tại cổng, tr. 162-163.

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant G as Cổng metro (Gate)
    participant F as Dịch vụ giá vé/hành trình
    participant T as Dịch vụ giao dịch
    participant M as MPGS
    participant I as Ngân hàng phát hành (Issuer)

    P->>G: Chạm vào
    G->>G: Kiểm tra hạn thẻ, danh sách chặn và xác thực ngoại tuyến theo hồ sơ Visa

    alt Không đạt kiểm tra cục bộ
        G-->>P: Từ chối/không mở cổng
    else Đạt kiểm tra cục bộ
        G-->>P: Chấp nhận/mở cổng ngay
        G->>F: Gửi sự kiện TAP_IN
        F->>F: Mở hành trình

        opt Tài khoản mới/chưa có chu kỳ gom
            F->>F: Tạo chu kỳ gom và mã gom
            F->>T: Yêu cầu xác minh trì hoãn
            T->>M: VERIFY 0 đồng
            M->>I: Chuyển yêu cầu xác minh
            I-->>M: Duyệt hoặc từ chối
            M-->>T: Kết quả

            alt Bị từ chối
                T-->>F: Xác minh thất bại
                F->>F: Tạo khoản nợ và cập nhật danh sách chặn cho lần sử dụng tiếp theo
            else Được duyệt
                T-->>F: Ghi nhận xác minh, không đổi hiển thị tại cổng
            end
        end

        P->>G: Chạm ra
        G->>F: Gửi sự kiện TAP_OUT
        F->>F: Ghép hành trình, tính giá và cộng vào chu kỳ

        alt Chu kỳ gom còn mở
            F-->>G: Đóng hành trình, chờ thêm lượt đi
        else Đóng chu kỳ gom
            F->>T: Yêu cầu thu tổng giá vé
            T->>M: AUTHORIZE tổng tiền gom
            M->>I: Yêu cầu cấp phép
            I-->>M: Duyệt hoặc từ chối
            M-->>T: Kết quả cấp phép

            alt Cấp phép bị từ chối
                T-->>F: Tạo khoản nợ
                F->>F: Cập nhật danh sách chặn và chuyển sang MIDR
            else Cấp phép được duyệt
                T->>M: CAPTURE tổng tiền gom
                M-->>T: Kết quả CAPTURE
                T-->>F: Cập nhật kết quả gom theo tr. 168
                F->>F: Đóng chu kỳ gom theo luồng nguồn
            end
        end
    end
```

> **[Cần xác nhận]** Nguồn tự mâu thuẫn về Visa: tr. 117 mô tả ODA/fDDA nhưng tr. 162 dùng CDA; tr. 59, 61 và 168 có dấu vết sao chép điều kiện “cấp phép danh nghĩa thành công” dù luồng Visa dùng `VERIFY` 0 đồng rồi `AUTHORIZE`/`CAPTURE` tổng tiền; chỉ lấy phần `AUTHORIZE`/`CAPTURE` tổng ở tr. 168, không lấy điều kiện danh nghĩa. Tr. 170 nằm trong chương Visa MTT Metro nhưng lặp nguyên nội dung Mastercard PAYG/FRR và cấp phép danh nghĩa. Tr. 172 ghi 4 lần/14 ngày và SLL, nhưng tr. 174-175 lại sao chép bảng Mastercard với FRR và tối thiểu 9 lần/45 ngày; tr. 176 trộn trường PAYG/mô hình giống bán lẻ. Không dùng các phần sao chép này làm căn cứ Visa. Phương pháp xác thực, chỉ báo, ngữ cảnh giao dịch và tên trường phải lấy từ tài liệu chính thức của Visa/tổ chức thanh toán.

---

# 26. Máy trạng thái chu kỳ gom (Aggregation State Machine)

**[Đề xuất kỹ thuật dựa trên PDF, tr. 134-142, 161-169 và 191]** Đây là các mã trạng thái mẫu, không phải hợp đồng chính thức của MPGS. Điểm khác biệt theo tổ chức thẻ phải được thể hiện trong chuyển trạng thái:

```mermaid
stateDiagram-v2
    [*] --> NONE
    NONE --> OPEN: Lần chạm hợp lệ đầu tiên
    OPEN --> JOURNEY_ACTIVE: TAP_IN
    JOURNEY_ACTIVE --> OPEN: TAP_OUT và cộng giá vé
    OPEN --> READY_TO_CLOSE: Đạt điều kiện đóng

    READY_TO_CLOSE --> CAPTURING: Mastercard PAYG
    READY_TO_CLOSE --> AUTHORIZING: Visa MTT
    AUTHORIZING --> CAPTURING: AUTHORIZE được duyệt
    AUTHORIZING --> DEBT: Từ chối nghiệp vụ đã xác nhận
    AUTHORIZING --> UNKNOWN: Lỗi kỹ thuật hoặc hết thời gian chờ

    CAPTURING --> PAID: CAPTURE thành công
    CAPTURING --> DEBT: CAPTURE thất bại đã xác nhận
    CAPTURING --> UNKNOWN: Lỗi kỹ thuật hoặc hết thời gian chờ
    UNKNOWN --> PAID: Tra soát/xác nhận bất đồng bộ thành công
    UNKNOWN --> DEBT: Xác nhận thất bại và đã phát sinh giá vé

    PAID --> CLOSED
    DEBT --> CLOSED: Đóng chu kỳ, khoản nợ còn vòng đời riêng
```

Mastercard PAYG đã có `AUTHORIZE` danh nghĩa ở đầu chu kỳ nên khi đóng chu kỳ đi thẳng tới `CAPTURE` tổng tiền, tr. 134 và 141. Visa MTT phải `AUTHORIZE` tổng tiền rồi mới `CAPTURE`, tr. 161 và 168. Không được coi lỗi kỹ thuật/hết thời gian chờ là khoản nợ thất bại chắc chắn trước khi tra soát.

## 26.1. Điều kiện đóng chu kỳ gom

**[Theo PDF, tr. 191]**

- Có thể dừng sau số hành trình định trước;
- Có thể đặt hạn mức giá vé gom thấp hơn cho tài khoản tái phạm;
- Hành động phải khác nhau theo quy tắc của từng tổ chức thẻ;
- Với Mastercard, thời gian tối đa là 14 ngày từ lần chạm đầu.

**[Đề xuất kỹ thuật]** Các điều kiện bổ sung phải cấu hình theo tổ chức thẻ/đơn vị chấp nhận thanh toán:

- Kết thúc ngày vận hành (service day);
- Đạt ngưỡng số tiền nội bộ;
- Hành khách yêu cầu quyết toán (settle);
- Phát hiện mẫu rủi ro;
- Đóng thủ công hoặc theo lịch.

---

# 27. Máy trạng thái hành trình (Journey State Machine)

**[Đề xuất kỹ thuật]** PDF không định nghĩa máy trạng thái hành trình, giá mặc định/tối đa hoặc cách xử lý thiếu lượt chạm. Các mã dưới đây chỉ là mẫu thiết kế:

```mermaid
flowchart TB
    START(["Bắt đầu"]) --> CREATED["CREATED"]
    CREATED --> TAPPED_IN["TAPPED_IN"]
    TAPPED_IN -->|Lượt chạm ra hợp lệ| TAPPED_OUT["TAPPED_OUT"]
    TAPPED_IN -->|Thiếu chạm ra hoặc hết thời hạn| INCOMPLETE["INCOMPLETE"]
    TAPPED_OUT --> FARE_CALCULATED["FARE_CALCULATED"]
    INCOMPLETE -->|Áp dụng chính sách đã được phê duyệt| FARE_CALCULATED
    FARE_CALCULATED --> AGGREGATED["AGGREGATED"]
    AGGREGATED --> PAID["PAID"]
    AGGREGATED --> DEBT["DEBT"]
    PAID --> CLOSED["CLOSED"]
    DEBT -->|Chỉ đóng hành trình, không đóng khoản nợ| CLOSED
```

Các chính sách khách hàng phải chốt trước khi lập trình:

- Thiếu chạm vào (missing tap-in);
- Thiếu chạm ra (missing tap-out);
- Chuyển tuyến;
- Thời lượng hành trình tối đa (maximum journey duration);
- Trần theo ngày/tuần (daily/weekly cap);
- Hành khách miễn/giảm giá;
- Điều chỉnh/hoàn giá vé (fare adjustment/refund).

---

# 28. Quản lý danh sách chặn (Deny List Management)

**[Theo PDF] Nguồn:** tr. 48, 63 và 188-189.

Phải tách việc tạo khoản nợ khỏi việc chặn thẻ. Từ chối thời gian thực trước khi hành khách đi có thể tạo mục chặn nhưng không tạo nợ; từ chối trì hoãn/gom sau khi đã phát sinh giá vé mới tạo nợ.

**[Đề xuất kỹ thuật dựa trên quy tắc PDF]**

```mermaid
flowchart TD
    A["Cấp phép bị từ chối"] --> B{"Lý do kỹ thuật?"}
    B -->|Có| C["Không thêm danh sách chặn<br/>Tra soát/thử lại an toàn"]
    B -->|Không| D["Phân loại mã phản hồi theo tổ chức thẻ"]
    D --> E{"Đã phát sinh giá vé chưa thu?"}
    E -->|Có| F["Tạo/cập nhật khoản nợ"]
    E -->|Không| G["Không tạo khoản nợ"]
    F --> H["Tạo mục danh sách chặn bằng mã thay thế/PAR/giá trị băm<br/>(token/PAR/hash)"]
    G --> H
    H --> I["Phát hành phiên bản danh sách mới"]
    I --> J["Thiết bị đầu cuối/hệ thống trung gian<br/>(middle office) nhận bản mới"]
    J --> K["Xác nhận phiên bản và áp dụng ở lần chạm sau"]

    L["Cấp phép thu hồi nợ được duyệt"] --> M["Gỡ mục danh sách chặn"]
    M --> N["Phát hành phiên bản mới"]
    N --> O["Thiết bị đầu cuối nhận thay đổi"]
```

Yêu cầu tại tr. 188 phải giữ đúng mức quy phạm:

- **Bắt buộc (must):** hệ thống hậu kiểm đưa thẻ vào danh sách chặn và cung cấp danh sách cho thiết bị đầu cuối hoặc hệ thống trung gian (middle office) trong 60 phút sau lần cấp phép liên quan bị ngân hàng phát hành từ chối;
- **Khuyến nghị (should not):** không thêm thẻ khi cấp phép bị từ chối vì lý do kỹ thuật;
- **Khuyến nghị (should):** liên kết mục danh sách chặn/danh sách cho phép với tham chiếu tài khoản thanh toán (Payment Account Reference - PAR) nếu có;
- **Bắt buộc (must):** gỡ thẻ và phân phối thay đổi trong 60 phút sau khi cấp phép thu hồi nợ được duyệt.

Các bước phát hành phiên bản, tải xuống, xác nhận và thử lại khi đồng bộ lỗi trong sơ đồ là **[Đề xuất kỹ thuật]**. Tr. 48 chỉ xác nhận danh sách được quản lý theo phiên bản; tr. 49 có giám sát phiên bản danh sách chặn.

**[Đề xuất kỹ thuật]** Danh sách chặn nên có:

| Trường kỹ thuật | Ý nghĩa |
|---|---|
| `entry_id` | Mã duy nhất của mục danh sách chặn |
| `payment_account_ref` | Tham chiếu tài khoản thanh toán đã được bảo vệ |
| `reason_category` | Nhóm lý do bị chặn |
| `source_transaction_id` | Giao dịch nguồn làm phát sinh mục chặn |
| `status` | Trạng thái hiện tại của mục chặn |
| `version_added` | Phiên bản danh sách bắt đầu chứa mục này |
| `version_removed` | Phiên bản danh sách đã gỡ mục này, nếu có |
| `effective_from` | Thời điểm bắt đầu hiệu lực |
| `expires_at` | Thời điểm hết hiệu lực, nếu có |
| `created_by` | Tác nhân hoặc quy trình tạo mục |
| `rule_version` | Phiên bản quy tắc đưa ra quyết định |
| `audit_metadata` | Dữ liệu phục vụ kiểm toán |

---

# 29. Vòng đời thu hồi nợ (Debt Recovery Lifecycle)

**[Theo PDF] Nguồn:** tr. 62-65, 84-89, 118-122, 143-148, 171-176 và các quy tắc triển khai tại tr. 188-189.

Phải phân loại mã phản hồi **trước** khi quyết định thử lại:

- Mastercard: nhóm có thể thu hồi (`Recoverable`) đi vào thu hồi nợ, tr. 87; nhóm không thể thu hồi (`Unrecoverable`) có thể đi thẳng tới xét FRR, tr. 87; nhóm tạm thời có thể thu hồi (`Temporarily Recoverable`) được thử theo cửa sổ rồi mới trở thành không thể thu hồi, tr. 88; nhóm không thể yêu cầu bồi hoàn (`Not Claimable`) thuộc trách nhiệm đơn vị vận tải, tr. 88.
- Visa Category 1 tại tr. 121 **không được gửi lại** yêu cầu cấp phép để tìm kết quả duyệt; chỉ xét SLL khi thỏa toàn bộ điều kiện Visa.
- **[Đề xuất kỹ thuật]** Lỗi kỹ thuật hoặc trạng thái chưa biết phải tra soát/thử lại an toàn, không được tự động coi là từ chối nghiệp vụ; các trang PDF được dẫn không định nghĩa trạng thái `UNKNOWN` hay thủ tục tra soát/thử lại an toàn.

**[Đề xuất kỹ thuật]** Máy trạng thái chuẩn hóa:

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> CLASSIFYING
    CLASSIFYING --> SCHEDULED: Có thể/tạm thời có thể thu hồi (Recoverable/Temporarily Recoverable)
    CLASSIFYING --> FRR_SLL_ELIGIBLE: Nhóm không thử lại và đủ điều kiện
    CLASSIFYING --> MERCHANT_LIABILITY: Không thể yêu cầu bồi hoàn (Not Claimable)/không đủ điều kiện

    SCHEDULED --> ATTEMPTING
    ATTEMPTING --> RECOVERED: Được duyệt
    ATTEMPTING --> SCHEDULED: Được phép thử lại
    ATTEMPTING --> TECHNICAL_RETRY: Lỗi kỹ thuật/hết thời gian chờ
    TECHNICAL_RETRY --> SCHEDULED: Sau tra soát
    ATTEMPTING --> FRR_SLL_ELIGIBLE: Hết số lần và đủ điều kiện
    ATTEMPTING --> MERCHANT_LIABILITY: Không thể yêu cầu chia sẻ

    FRR_SLL_ELIGIBLE --> CLAIMED
    RECOVERED --> CLOSED
    CLAIMED --> CLOSED
    MERCHANT_LIABILITY --> WRITTEN_OFF
```

## 29.1. Các kênh thu nợ trong PDF

**[Theo PDF, tr. 64 và 189]**

1. Bộ lập lịch do đơn vị chấp nhận thanh toán khởi tạo (merchant-initiated scheduler);
2. Chủ thẻ chạm tại thiết bị có người trực/không người trực (attended/unattended terminal);
3. Ứng dụng/cổng web (app/web portal);
4. Trung tâm cuộc gọi/bàn hỗ trợ (call center/service desk);
5. Giao dịch có mặt thẻ hoặc không có mặt thẻ (Card-Present/Card-Not-Present - CP/CNP), tùy luồng.

## 29.2. Bộ lập lịch đề xuất

**[Đề xuất kỹ thuật]**

```mermaid
flowchart TD
    A["Khoản nợ đến hạn thử"] --> B{"Hết số lần/thời hạn?"}
    B -->|Có| C["Phân loại lại: đủ điều kiện FRR/SLL hay đơn vị vận tải chịu"]
    B -->|Không| D["Tạo lần thử an toàn khi gọi lặp"]
    D --> E["AUTHORIZE số tiền nợ"]
    E --> F{"Kết quả"}
    F -->|Được duyệt| G["CAPTURE nếu luồng yêu cầu"]
    G --> H["Đánh dấu đã thu và gỡ danh sách chặn"]
    F -->|Được phép thử lại| I["Tính thời điểm thử tiếp"]
    I --> A
    F -->|Không được thử lại| C
    F -->|Lỗi kỹ thuật/chưa biết| J["Tra soát và thử lại an toàn"]
    J --> A
```

Các số trong PDF không được mã hóa cứng:

- Luồng Mastercard (Mastercard flow) nêu 9 lần trong 45 ngày tại tr. 85, 88, 144 và 147;
- Luồng Visa (Visa flow) nêu 4 lần trong 14 ngày tại tr. 119 và 172;
- Tr. 189 khuyến nghị Mastercard tối đa ba lần mỗi tuần; số lần/khoảng cách nên cấu hình được và không nên thử vô hạn.

> **[Cần xác nhận]** Tr. 174-175 nằm trong phần Visa metro nhưng sao chép bảng Mastercard, ghi FRR và tối thiểu 9 lần/45 ngày; tr. 176 trộn trường PAYG/mô hình giống bán lẻ. Không lấy 9 lần/45 ngày, FRR hoặc các trường đó làm chính sách Visa khi chưa có xác nhận chính thức.

Vì vậy chính sách thử lại phải **cấu hình theo tổ chức thẻ (scheme-configurable)** và được xác nhận với tổ chức thanh toán/ngân hàng phát hành.

**[Theo PDF, tr. 188-189]** Nếu phản hồi cấp phép trả về PAN thì phải dùng PAN đó cho giao dịch thu nợ CNP; kênh trả nợ chỉ nên nhận tài khoản của thẻ đang nằm trong danh sách chặn. Nếu hành khách trả nợ bằng phương thức/tài khoản khác, Mastercard khuyến nghị chỉ gỡ thẻ gốc sau một cấp phép danh nghĩa thành công.

---

# 30. Rủi ro chuyến đi đầu tiên (First Ride Risk, FRR) và hạn mức trách nhiệm chia sẻ (Shared Liability Limit, SLL)

**[Theo PDF] Nguồn:** ánh xạ Mastercard/Visa tại tr. 57 và 63; khái niệm tại tr. 65; Mastercard FRR tại tr. 90-92 và 149-151; Visa SLL tại tr. 123-125 và 177-179.

- **Mastercard:** rủi ro chuyến đi đầu tiên (First Ride Risk - FRR).
- **Visa:** hạn mức trách nhiệm chia sẻ (Shared Liability Limit - SLL).

Đây là cơ chế chia sẻ trách nhiệm tài chính cho giao dịch vận tải không tiếp xúc đầu tiên không được duyệt khi thỏa điều kiện; không phải quy trình thu hồi nợ thông thường, tr. 65.

```mermaid
flowchart TD
    A["Cấp phép thất bại"] --> B["Phân loại mã phản hồi theo tổ chức thẻ"]
    B --> C{"Được phép/cần thử thu nợ?"}
    C -->|Có| D["Thử thu hồi nợ theo cửa sổ được phép"]
    D --> E{"Thu được?"}
    E -->|Có| F["Đóng khoản nợ và gỡ danh sách chặn"]
    E -->|Không| G{"Hết số lần và đủ điều kiện FRR/SLL?"}
    C -->|Không| G
    G -->|Không| H["Đơn vị vận tải chịu trách nhiệm/xóa sổ"]
    G -->|Có| I["Tạo yêu cầu FRR/SLL hoặc bản xuất trình"]
    I --> J["Xử lý trách nhiệm tài chính"]
    J --> K["Thẻ vẫn nằm trong danh sách chặn"]
    K --> L["Cần cấp phép thu hồi/xác minh khác 0 trước khi gỡ"]
```

Mastercard `Unrecoverable` có thể đi thẳng tới FRR, tr. 87; Visa Category 1 không được thử cấp phép lại, tr. 121. Vì vậy không được bắt mọi giao dịch thất bại đi qua cùng một số lần thu nợ trước khi xét FRR/SLL.

**[Theo PDF, tr. 92, 125, 151 và 179]** Thu được tiền qua cơ chế chia sẻ trách nhiệm không tự động gỡ thẻ khỏi danh sách chặn. Muốn cho thẻ đi lại, phải thực hiện một cấp phép thu hồi nợ khác 0 để xác minh trạng thái thẻ.

> **[Cần xác nhận]** Các trang Visa 124-125 và 177-179 có tiêu đề SLL nhưng phần thân, tên danh sách và trường API vẫn dùng FRR/`FIRST_RIDE_RISK` của Mastercard. Không dùng các tên trường đó làm hợp đồng Visa nếu chưa có xác nhận chính thức.

---

# 31. Xác minh để gỡ chặn sau khi khoản nợ đã được xử lý (Zero Debt Recovery)

**[Theo PDF] Nguồn:** quan hệ danh sách tại tr. 48; yêu cầu xác minh khác 0 tại tr. 92; các luồng tại tr. 93-98, 126-131, 152-158 và 180-186.

Tên `Zero Debt Recovery` dễ gây hiểu nhầm. Trong PDF, sau khi FRR/SLL hoặc cơ chế chia sẻ trách nhiệm tương ứng đã xử lý phần trách nhiệm tài chính nhưng thẻ vẫn bị chặn, hệ thống gửi một cấp phép **khác 0 bằng số tiền nợ** để xác minh trạng thái thẻ rồi hoàn tác giao dịch đó. Giao dịch xác minh này không phải là lần thanh toán lại khoản nợ đã được FRR/SLL xử lý.

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant C as Trung tâm cuộc gọi của tổ chức thanh toán
    participant F as Dịch vụ giá vé/nợ
    participant T as Dịch vụ giao dịch
    participant G as MPGS
    participant L as Dịch vụ danh sách chặn

    P->>C: Yêu cầu xử lý thẻ đang bị chặn
    C->>F: Tra cứu danh sách xác minh không nợ (Zero Debt Recovery List) và trạng thái thẻ
    F-->>C: Trả trạng thái và lý do chặn
    C->>F: Khởi tạo xác minh khác 0
    F->>T: AUTHORIZE bằng số tiền nợ
    T->>G: Gửi cấp phép
    G-->>T: Duyệt hoặc từ chối

    alt Cấp phép bị từ chối
        T-->>F: Xác minh thất bại
        F-->>C: Giữ thẻ trong danh sách chặn
    else Cấp phép được duyệt
        T-->>F: Xác minh trạng thái thẻ thành công
        F->>L: Gỡ mục danh sách chặn và phát hành phiên bản mới
        L-->>F: Xác nhận phiên bản

        F->>T: Bắt buộc VOID giao dịch xác minh
        T->>G: VOID giao dịch đích
        G-->>T: Kết quả VOID

        alt VOID thành công
            T-->>F: Đóng xử lý hoàn tác
        else VOID thất bại
            T-->>F: Ghi danh sách hoàn tác xác minh không nợ (Zero Debt Recovery Reversal List)
            F->>T: Lập lịch thử lại VOID đến khi thành công
        end

        F-->>C: Thẻ được dùng lại sau khi đồng bộ danh sách chặn
    end
```

**[Theo PDF, tr. 95-97]** `VOID`/hoàn tác không phải bước tùy chọn. Nếu thất bại, hệ thống phải cập nhật danh sách hoàn tác xác minh không nợ (Zero Debt Recovery Reversal List), thông báo hoàn tiền sớm nhất có thể và tiếp tục gửi lại cho đến khi thành công.

---

# 32. Thiết bị đầu cuối ngoại tuyến và lưu rồi chuyển tiếp (Terminal Offline/Store-and-Forward)

**[Diễn giải từ PDF, tr. 49-51, 77, 110, 188 và 191]** Nguồn yêu cầu kiểm tra cục bộ, danh sách chặn, cấp phép trì hoãn, đồng bộ thiết bị và thu thập dữ liệu giao dịch. PDF không đặc tả một giao thức lưu rồi chuyển tiếp hoàn chỉnh.

> **[Cần xác nhận]** Không dùng CDA làm quy tắc chung cho mọi tổ chức thẻ. Mastercard nêu CDA tại tr. 77; Visa KFT/MTT nêu ODA/fDDA tại tr. 110 và 117, trong khi một số slide Visa lại sao chép CDA. Thiết bị phải dùng hồ sơ xác thực ngoại tuyến đã được tổ chức thẻ/tổ chức thanh toán phê duyệt.

**[Đề xuất kỹ thuật]** Luồng ngoại tuyến an toàn:

```mermaid
flowchart TD
    A["Hành khách chạm thẻ"] --> B["Kiểm tra đồng hồ, hạn thẻ và xác thực ngoại tuyến theo hồ sơ"]
    B --> C{"Khớp danh sách chặn cục bộ?"}
    C -->|Có| D["Từ chối"]
    C -->|Không| E{"Có kết nối mạng?"}
    E -->|Có| F["Thực hiện chính sách trực tuyến/trì hoãn"]
    E -->|Không| G{"Chính sách rủi ro ngoại tuyến cho phép?"}
    G -->|Không| D
    G -->|Có| H["Chấp nhận/mở cổng"]
    H --> I["Ghi nhật ký ngoại tuyến đã ký"]
    I --> J["Tăng số thứ tự đơn điệu"]
    J --> K["Kết nối lại"]
    K --> L["Tải lô dữ liệu lên theo cơ chế an toàn khi gọi lặp"]
    L --> M["Hệ thống hậu kiểm xác minh chữ ký và thứ tự"]
    M --> N["Xử lý cấp phép/gom giao dịch"]
```

Nhật ký thiết bị đầu cuối đề xuất gồm:

- Mã thiết bị/mã thiết bị đầu cuối (`Device ID/TID`);
- Số thứ tự chỉ tăng (monotonic sequence);
- Thời điểm chạm và trạng thái đồng hồ an toàn;
- Mã thay thế/băm/tham chiếu tài khoản thanh toán (token/hash/PAR);
- Dữ liệu EMV tối thiểu cần thiết trong phạm vi được phép;
- Quyết định tại cổng và phiên bản quy tắc;
- Chữ ký hoặc mã xác thực thông điệp (Message Authentication Code - MAC);
- Trạng thái tải dữ liệu lên.

**[Theo PDF, tr. 191]** Hệ thống phải thu dữ liệu giao dịch ở cả cổng vào và cổng ra nếu áp dụng, đồng thời nên thu cả lần kiểm tra điều kiện bị thất bại. Dữ liệu Mastercard Contactless nhạy cảm không được lưu sau khi cấp phép; do đó nhật ký ngoại tuyến phải có chính sách xóa/thu hẹp dữ liệu ngay sau xử lý và tuân thủ PCI DSS.

---

# 33. Luồng quản lý thiết bị (Device Management Flow)

**[Theo PDF] Nguồn:** tr. 49-50 và 193.

PDF trực tiếp yêu cầu hoặc minh họa:

- Tr. 49: giám sát thông tin thiết bị đầu cuối, bộ nhớ, phần cứng, phiên bản phần sụn, vị trí, kết nối, phiên bản ứng dụng, nhật ký hoạt động, phiên bản danh sách chặn, cùng hồ sơ vận tải/EMV;
- Tr. 50: tích hợp thiết bị với máy chủ quản lý thiết bị (MDM Server) để cập nhật ứng dụng, quản lý hồ sơ EMV và trạng thái thiết bị; tích hợp với phân hệ quản lý thiết bị cho danh sách thanh toán;
- Tr. 193: phạm vi phát triển dịch vụ trên thiết bị và phân hệ quản lý thiết bị.

PDF không mô tả quy trình phê duyệt triển khai, chữ ký gói, nhóm đích, xác nhận cài đặt hoặc quay lui. Sơ đồ sau là **[Đề xuất kỹ thuật]**, trong đó hệ thống quản lý thiết bị (Device Management System - DMS) là tên kiến trúc làm việc:

```mermaid
sequenceDiagram
    autonumber
    participant O as Nhân sự vận hành thiết bị
    participant D as Hệ thống quản lý thiết bị (DMS)
    participant M as Máy chủ quản lý thiết bị (MDM Server)
    participant T as Thiết bị đầu cuối (Terminal)
    participant G as Dịch vụ giám sát (Monitoring)

    T->>D: Tín hiệu sống, phiên bản ứng dụng/phần sụn/danh sách/hồ sơ
    D->>G: Chỉ số sức khỏe và sự kiện
    O->>D: Phát hành phiên bản ứng dụng/hồ sơ/danh sách
    D->>D: Kiểm tra phê duyệt và nhóm đích
    D->>M: Tạo công việc triển khai
    M->>T: Tải gói/cấu hình đã ký
    T->>T: Xác minh chữ ký và tính tương thích

    alt Thành công
        T-->>M: Phiên bản đã cài và đang hoạt động
        M-->>D: Xác nhận thành công
    else Thất bại
        T-->>M: Mã lỗi/nhật ký
        M-->>D: Báo thất bại
        D->>M: Quay lui hoặc hủy theo chính sách
    end
```

---

# PHẦN V - THIẾT KẾ CHO ĐỘI LẬP TRÌNH

# 34. Mô hình miền (Domain Model) tổng thể

> **[Đề xuất kỹ thuật]** Toàn bộ mục 34-44 là thiết kế tham khảo được suy ra từ các năng lực (capability) và luồng trong PDF, không phải mô hình dữ liệu, hợp đồng API hay đặc tả triển khai chính thức của MPGS/NAPAS. Mọi cấu trúc phải được khách hàng, tổ chức thanh toán (acquirer) và tổ chức thẻ phê duyệt trước khi dùng trong môi trường vận hành chính thức (production).

```mermaid
erDiagram
    MERCHANT ||--o{ SERVICE : owns
    MERCHANT ||--o{ MID : has
    SERVICE ||--o{ TERMINAL : uses
    SERVICE ||--o{ FARE_POLICY : configures
    TERMINAL ||--o{ TAP_EVENT : produces
    PAYMENT_ACCOUNT_REF ||--o{ TAP_EVENT : used_for
    TAP_EVENT }o--o| JOURNEY : may_belong_to
    JOURNEY }o--o| AGGREGATION_CYCLE : may_aggregate_into
    JOURNEY o|--o{ PAYMENT_ORDER : may_create_for_known_fare
    AGGREGATION_CYCLE o|--o{ PAYMENT_ORDER : may_create_for_aggregation
    PAYMENT_ORDER ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT_ATTEMPT ||--o{ PROVIDER_MESSAGE : exchanges
    PAYMENT_ORDER ||--o{ REFUND_ORDER : may_have_refunds
    REFUND_ORDER ||--o{ REFUND_ATTEMPT : attempts
    REFUND_ATTEMPT ||--o{ PROVIDER_MESSAGE : exchanges
    PAYMENT_ORDER ||--o| DEBT : may_create
    DEBT ||--o{ DEBT_RECOVERY_ATTEMPT : retried_by
    PAYMENT_ACCOUNT_REF ||--o{ DENY_LIST_ENTRY : may_have
    DEBT ||--o| FRR_SLL_CLAIM : may_generate
    PAYMENT_ATTEMPT ||--o{ LEDGER_ENTRY : posts
    REFUND_ATTEMPT ||--o{ LEDGER_ENTRY : posts
    RECONCILIATION_BATCH ||--o{ RECONCILIATION_ITEM : contains
    PAYMENT_ATTEMPT ||--o{ RECONCILIATION_ITEM : matched_by
```

Các nhãn quan hệ được giữ ở dạng định danh Mermaid: sở hữu (`owns`), có (`has`), sử dụng (`uses`), cấu hình (`configures`), tạo ra (`produces`), được dùng cho (`used_for`), có thể thuộc về (`may_belong_to`), có thể được gom vào (`may_aggregate_into`), có thể tạo lệnh thanh toán giá vé biết trước/kỳ gom (`may_create_for_known_fare`/`may_create_for_aggregation`), thực hiện lần thử (`attempts`), trao đổi (`exchanges`), có thể có lệnh hoàn tiền (`may_have_refunds`), có thể tạo nợ (`may_create`), được thử lại bởi (`retried_by`), có thể có (`may_have`), có thể phát sinh (`may_generate`), ghi bút toán (`posts`), chứa (`contains`) và được ghép bởi (`matched_by`). Quan hệ tùy chọn cho phép lần chạm bị từ chối không có hành trình và luồng giá vé biết trước không bắt buộc đi qua kỳ gom.

## 34.1. Ngữ cảnh giới hạn (Bounded Context) đề xuất

| Ngữ cảnh | Gốc tổng hợp (Aggregate Root) chính | Giao tiếp |
|---|---|---|
| Cấu hình đơn vị chấp nhận thanh toán (Merchant Configuration) | `Merchant`, `Service`, `RoutingProfile` | Sự kiện cấu hình và giao diện lập trình ứng dụng (Application Programming Interface, API) |
| Vận tải công cộng (Transit) | `Journey`, `FarePolicy`, `AggregationCycle` | Sự kiện và API giá vé đồng bộ |
| Thanh toán (Payment) | `PaymentOrder`, `PaymentAttempt`, `RefundOrder`, `RefundAttempt` | Bộ chuyển đổi cổng thanh toán và sự kiện (gateway adapter/event) |
| Rủi ro (Risk) | `RiskEvaluation`, `DenyListEntry` | Đánh giá đồng bộ và sự kiện danh sách |
| Nợ cước (Debt) | `Debt`, `DebtRecoveryAttempt`, `FrrSllClaim` | Bộ lập lịch, sự kiện và lệnh thanh toán (scheduler/event/payment command) |
| Thiết bị (Device) | `Device`, `DeploymentJob` | Bảo mật tầng truyền tải xác thực hai chiều (Mutual TLS, mTLS) và giao thức thiết bị |
| Tài chính (Finance) | `Ledger`, `ReconciliationBatch` | Lô, tệp và sự kiện (batch/file/event) |
| Danh tính (Identity) | `User`, `Role`, `Scope` | Kết nối OpenID (OpenID Connect, OIDC) và API phân quyền |

---

# 35. Lệnh thanh toán (Payment Order) và lần thử thanh toán (Payment Attempt)

Không nên dùng một bảng (table) `transaction` cho mọi thứ. Nên tách:

- **`PaymentOrder`:** ý định nghiệp vụ cần thu bao nhiêu, cho hành trình/kỳ tổng hợp (journey/aggregation) nào;
- **`PaymentAttempt`:** từng lần gọi nhà cung cấp (provider);
- **`RefundOrder`/`RefundAttempt`:** ý định hoàn tiền và từng lần gọi hoàn tiền, cùng tham chiếu tới `PaymentOrder` gốc;
- **`ProviderMessage`:** yêu cầu/phản hồi (request/response) đã che dữ liệu nhạy cảm;
- **`LedgerEntry`:** bút toán thể hiện tác động tài chính;
- **`ReconciliationItem`:** kết quả đối soát.

```mermaid
flowchart LR
    O[PaymentOrder - 32.000 VND]
    A1[Lần thử 1 - MPGS - UNKNOWN]
    A2[Truy vấn trạng thái - MPGS - APPROVED]
    C[Ghi nhận tiền - SUCCESS]
    R[Đối soát - MATCHED]
    S[Quyết toán - SETTLED]

    O --> A1 --> A2 --> C --> R --> S
```

---

# 36. Máy trạng thái (State Machine) chuẩn hóa

## 36.1. Lệnh thanh toán (`PaymentOrder`)

Các trạng thái (state) viết hoa dưới đây là mã định danh (identifier) đề xuất; PDF không định nghĩa một máy trạng thái chuẩn duy nhất.

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> VALIDATING
    VALIDATING --> REJECTED
    VALIDATING --> ROUTED
    ROUTED --> PROCESSING
    PROCESSING --> AUTHORIZED
    PROCESSING --> DECLINED
    PROCESSING --> UNKNOWN
    UNKNOWN --> AUTHORIZED
    UNKNOWN --> DECLINED
    AUTHORIZED --> CAPTURED
    AUTHORIZED --> REVERSED
    CAPTURED --> RECONCILED
    RECONCILED --> SETTLED
```

**[Đề xuất kỹ thuật]** Hoàn tiền được mô hình hóa bằng `RefundOrder`/`RefundAttempt` riêng nên có thể khởi tạo sau `CAPTURED`, `RECONCILED` hoặc `SETTLED`. `PaymentOrder` gốc giữ `refunded_amount` và trạng thái hoàn tiền suy ra như `PARTIAL`/`FULL`; không bị ép rời khỏi vòng đời đối soát/quyết toán ở trên.

| Vòng đời bộ kết nối ở mục 15 | Trạng thái `PaymentOrder` gần tương ứng | Cách hiểu |
|---|---|---|
| `SENT` | `PROCESSING` | Đã gửi ít nhất một lần gọi nhà cung cấp |
| `APPROVED` | `AUTHORIZED` hoặc `CAPTURED` | Phụ thuộc thao tác được duyệt là cấp phép hay ghi nhận thu tiền |
| `DECLINED` | `DECLINED` khi cấp phép ban đầu bị từ chối | Lỗi của thao tác sau không được tùy tiện ghi đè trạng thái lệnh gốc |
| `UNKNOWN` | `UNKNOWN` nếu kết quả đó quyết định trạng thái lệnh | Phải tra soát trước khi kết luận |
| `REVERSAL_PENDING` | Giữ trạng thái hiện tại và ghi hành động đang chờ | Đây là trạng thái vận hành của lần gọi, chưa phải kết quả cuối |
| `REVERSED`/`VOIDED` | `REVERSED` khi tác động nghiệp vụ đã bị hủy | Vẫn lưu loại thao tác gốc ở `PaymentAttempt` |
| `REFUNDED` | Trạng thái suy ra từ `RefundOrder` | Cho phép hoàn một phần hoặc toàn phần sau đối soát/quyết toán |

## 36.2. Mục danh sách từ chối (`DenyListEntry`)

**Căn cứ nghiệp vụ:** PDF tr. 48 và 188-189 mô tả quản lý danh sách theo phiên bản, điều kiện thêm/gỡ thẻ và thời hạn phân phối. Tên mã trạng thái (state) và cơ chế xác nhận phiên bản dưới đây là **[Đề xuất kỹ thuật]**.

```mermaid
stateDiagram-v2
    [*] --> PENDING_PUBLISH
    PENDING_PUBLISH --> ACTIVE: Đã phát hành phiên bản
    ACTIVE --> PENDING_REMOVAL: Đã thu nợ/xác minh
    PENDING_REMOVAL --> REMOVED: Đã xác nhận phiên bản gỡ bỏ
    ACTIVE --> EXPIRED: Chính sách hết hiệu lực
```

---

# 37. Thiết kế giao diện lập trình ứng dụng (API Design)

**Căn cứ:** PDF tr. 36 liệt kê nhóm API thương mại điện tử; PDF tr. 51 liệt kê các yêu cầu/phản hồi cho vận tải công cộng (transit); PDF tr. 188-192 nêu các chức năng cần phát triển. Các đường dẫn và tải dữ liệu API (API path/payload) dưới đây đều là **[Đề xuất kỹ thuật]**, không phải hợp đồng chính thức (contract).

## 37.1. Giao diện lập trình ứng dụng bên ngoài/thiết bị (External/Device API)

| API | Mục đích |
|---|---|
| `POST /v1/taps` | Nhận sự kiện chạm vào/chạm ra (tap-in/tap-out) |
| `GET /v1/taps/{id}` | Truy vấn (query) trạng thái chạm thẻ |
| `POST /v1/journeys/{id}/adjustments` | Điều chỉnh hành trình (journey) có kiểm soát |
| `GET /v1/fare-profiles/{version}` | Thiết bị đầu cuối tải hồ sơ giá vé (fare profile) |
| `GET /v1/deny-lists/{version}` | Thiết bị đầu cuối tải phần thay đổi/toàn bộ danh sách (delta/full) |
| `POST /v1/devices/heartbeat` | Gửi tình trạng và phiên bản thiết bị (device health/version) |
| `POST /v1/inspections/validate` | Kiểm soát viên (inspector) kiểm tra trạng thái đã ghi nhận vào hệ thống (check-in) |

## 37.2. Giao diện lập trình ứng dụng thanh toán (Payment API)

| API | Mục đích |
|---|---|
| `POST /v1/payment-orders` | Tạo ý định thanh toán (payment intent) |
| `POST /v1/payment-orders/{id}/authorize` | Cấp phép giao dịch (authorization) |
| `POST /v1/payment-orders/{id}/capture` | Ghi nhận/thu tiền (capture) |
| `POST /v1/payment-attempts/{id}/inquiry` | Truy vấn để xác minh trạng thái chưa xác định (`UNKNOWN`) |
| `POST /v1/payment-attempts/{id}/reverse` | Hoàn nguyên giao dịch (reversal) |
| `POST /v1/payments/{id}/refunds` | Hoàn tiền (refund) |
| `GET /v1/payment-orders/{id}` | Truy vấn trạng thái chuẩn (canonical state) |

## 37.3. Giao diện lập trình ứng dụng nợ cước (Debt API)

| API | Mục đích |
|---|---|
| `POST /v1/debts/{id}/attempts` | Thử thu nợ thủ công hoặc do hệ thống khởi tạo |
| `POST /v1/debts/{id}/zero-debt-verifications` | Luồng xác minh/khôi phục không nợ (verification/recovery flow) |
| `POST /v1/debts/{id}/claims` | Lệnh yêu cầu xử lý FRR/SLL (claim command) |
| `GET /v1/clients/{id}/debts` | Cổng hành khách/truy vấn nợ (passenger portal/query) |

## 37.4. Mẫu yêu cầu chạm thẻ (tap request)

```json
{
  "eventId": "tap_01JXYZ",
  "idempotencyKey": "device-8821-seq-2219001",
  "deviceId": "dev_gate_8821",
  "terminalId": "TID_0008821",
  "eventType": "TAP_IN",
  "eventTime": "2026-07-29T09:15:04.221+07:00",
  "stationId": "CAT_LINH",
  "serviceId": "METRO_2A",
  "paymentInstrument": {
    "token": "tok_scope_xxx",
    "panHash": "sha256_xxx",
    "par": "par_xxx",
    "maskedPan": "520000******1234"
  },
  "protectedEmv": {
    "emvPayloadRef": "cde_emv_01JXYZ",
    "applicationCryptogramRef": "cde_ac_01JXYZ"
  },
  "terminalContext": {
    "offline": false,
    "fareProfileVersion": 31,
    "denyListVersion": 812,
    "emvProfileVersion": 7,
    "sequence": 2219001
  },
  "signature": "base64-signature"
}
```

**[Đề xuất kỹ thuật dựa trên PDF tr. 191]** PDF yêu cầu thu dữ liệu EMV, mã thay thế PAN và mã mật mã ứng dụng (application cryptogram), nhưng không quy định tên trường. Hai trường `protectedEmv` ở trên chỉ là tham chiếu mờ (opaque reference): dữ liệu EMV/mã mật mã thô phải đi qua kênh mã hóa vào môi trường dữ liệu chủ thẻ (CDE), không đi vào nhật ký hay dịch vụ nghiệp vụ thông thường.

## 37.5. Mẫu phản hồi (response)

```json
{
  "eventId": "tap_01JXYZ",
  "decision": "ACCEPT",
  "journeyId": "jrn_01JABC",
  "aggregationId": "agg_01JDEF",
  "reasonCode": "LOCAL_AND_BACKOFFICE_CHECK_PASSED",
  "paymentState": "INITIAL_VALIDATION_PENDING",
  "serverTime": "2026-07-29T09:15:04.315+07:00"
}
```

---

# 38. Tính lũy đẳng (Idempotency) và chống xử lý trùng lặp (duplicate)

Mỗi lệnh (command) có tác động tài chính phải có khóa lũy đẳng (idempotency key). PDF chỉ nêu yêu cầu bảo đảm tham chiếu giao dịch/đơn hàng duy nhất tại PDF tr. 15-16; cơ chế lưu khóa, băm yêu cầu và mã lỗi HTTP dưới đây là **[Đề xuất kỹ thuật]**.

```mermaid
sequenceDiagram
    participant C as Máy khách/Thiết bị đầu cuối
    participant API as API
    participant DB as Kho khóa lũy đẳng
    participant S as Dịch vụ

    C->>API: Yêu cầu có khóa K
    API->>DB: Tra cứu K
    alt Khóa chưa tồn tại
        DB-->>API: MISS
        API->>DB: Giữ chỗ K + hàm băm yêu cầu
        API->>S: Xử lý
        S-->>API: Kết quả
        API->>DB: Lưu kết quả
        API-->>C: Trả kết quả
    else Khóa tồn tại và cùng hàm băm yêu cầu
        DB-->>API: Kết quả đã lưu/đang xử lý
        API-->>C: Trả lại cùng kết quả/trạng thái
    else Khóa tồn tại nhưng nội dung khác
        DB-->>API: Xung đột
        API-->>C: 409 IDEMPOTENCY_KEY_REUSED
    end
```

---

# 39. Sự kiện nội bộ (Internal Events)

| Sự kiện | Bên phát (Producer) | Bên nhận (Consumer) ví dụ |
|---|---|---|
| `TapAccepted` | Vận tải công cộng | Hành trình, lịch sử |
| `JourneyCompleted` | Vận tải công cộng | Giá vé, báo cáo |
| `FareCalculated` | Giá vé | Tổng hợp, tài chính |
| `AggregationReadyToCollect` | Vận tải công cộng | Thanh toán |
| `PaymentAuthorized` | Thanh toán | Vận tải công cộng, lịch sử |
| `PaymentDeclined` | Thanh toán | Nợ cước, danh sách từ chối |
| `PaymentUnknown` | Thanh toán | Tiến trình truy vấn trạng thái, vận hành |
| `DebtRecovered` | Nợ cước | Danh sách từ chối, tài chính |
| `DenyListChanged` | Rủi ro/nợ cước | Phân phối xuống thiết bị |
| `ReconciliationCompleted` | Tài chính | Báo cáo, vận hành |
| `DeviceVersionChanged` | Thiết bị | Giám sát/kiểm toán |

Mẫu vỏ bao sự kiện (event envelope):

```json
{
  "eventId": "evt_01J...",
  "eventType": "PaymentDeclined",
  "eventVersion": 1,
  "occurredAt": "2026-07-29T09:20:00+07:00",
  "tenantId": "metro_operator_01",
  "aggregateId": "pay_01J...",
  "correlationId": "jrn_01J...",
  "causationId": "attempt_01J...",
  "data": {
    "responseCategory": "INSUFFICIENT_FUNDS",
    "providerResponseCode": "51"
  }
}
```

---

# 40. Lược đồ cơ sở dữ liệu (Database Schema) tối thiểu

| Nhóm dữ liệu | Các bảng đề xuất |
|---|---|
| Cấu hình đơn vị chấp nhận thanh toán | `merchant`, `service`, `acquiring_profile`, `merchant_mid`, `terminal`, `routing_profile`, `routing_route` |
| Rủi ro và giá vé | `risk_profile`, `risk_rule`, `fare_policy`, `station`, `route_line` |
| Hành trình vận tải | `journey`, `tap_event`, `aggregation_cycle`, `payment_account_ref` |
| Thanh toán và hoàn tiền | `payment_order`, `payment_attempt`, `refund_order`, `refund_attempt`, `provider_message` |
| Nợ cước và danh sách chặn | `debt`, `debt_recovery_attempt`, `deny_list_entry`, `frr_sll_claim` |
| Tài chính và đối soát | `ledger_entry`, `reconciliation_batch`, `reconciliation_item`, `settlement_record` |
| Thiết bị | `device`, `device_deployment`, `device_heartbeat` |
| Kiểm toán | `audit_event` |

## 40.1. Chỉ mục (Index) quan trọng

- `tap_event(device_id, device_sequence)` duy nhất (unique);
- `tap_event(payment_account_ref, event_time)`;
- `journey(payment_account_ref, state, opened_at)`;
- `aggregation_cycle(payment_account_ref, state, started_at)`;
- `payment_order(idempotency_key, tenant_id)` duy nhất;
- `payment_attempt(provider, provider_transaction_id)` duy nhất;
- `refund_order(payment_order_id, status)`;
- `refund_attempt(provider, provider_transaction_id)` duy nhất;
- `deny_list_entry(payment_account_ref, status)`;
- `debt(state, next_attempt_at)`;
- `device_heartbeat(device_id, received_at)`.

---

# 41. Mô hình lỗi (Error Model)

| Mã (Code) | Ý nghĩa | Hành vi |
|---|---|---|
| `TAP_INVALID_SIGNATURE` | Chữ ký thiết bị sai | Từ chối và phát cảnh báo bảo mật (security alert) |
| `TAP_REPLAY_DETECTED` | Số thứ tự/số dùng một lần (sequence/nonce) đã được dùng | Từ chối |
| `DENY_LISTED` | Tài khoản thanh toán đang bị chặn | Không mở cổng |
| `JOURNEY_ALREADY_OPEN` | Có hành trình đang hoạt động bất thường | Áp chính sách hoặc xử lý thủ công |
| `JOURNEY_NOT_FOUND` | Chạm ra không tìm thấy lần chạm vào | Áp giá vé mặc định hoặc đưa vào ngoại lệ |
| `FARE_POLICY_UNAVAILABLE` | Không có phiên bản chính sách giá vé hiệu lực | Áp chính sách an toàn khi lỗi (fail-safe policy) |
| `NO_ELIGIBLE_ROUTE` | Không có MID/cổng thanh toán phù hợp | Từ chối hoặc trì hoãn theo chính sách |
| `PROVIDER_TIMEOUT_UNKNOWN` | Chưa biết nhà cung cấp đã xử lý chưa | Truy vấn trạng thái, không thử lại mù |
| `PAYMENT_DECLINED` | Bị từ chối nghiệp vụ (business decline) | Phân loại nợ/danh sách từ chối |
| `SETTLEMENT_UNMATCHED` | Đối soát không khớp | Đưa vào hàng đợi ngoại lệ (exception queue) |
| `TENANT_ACCESS_DENIED` | Truy cập chéo đơn vị chấp nhận thanh toán | Trả 403/404 và ghi kiểm toán |

---

# 42. Danh sách kiểm tra bảo mật (Security Checklist) cho đội lập trình

**Căn cứ:** PDF tr. 20, 29, 31, 33 và 191-192 nêu quản lý khóa/token, chứng thư SSL, xác thực đa yếu tố, phân tách và thời hạn lưu dữ liệu thẻ. Các biện pháp chi tiết còn lại dưới đây là **[Đề xuất kỹ thuật]**.

## 42.1. Giao diện lập trình ứng dụng (API) và danh tính (identity)

- Giao thức ủy quyền mở phiên bản 2 (Open Authorization 2.0, OAuth 2.0) và kết nối OpenID (OpenID Connect, OIDC) cho cổng/người dùng;
- bảo mật tầng truyền tải xác thực hai chiều (Mutual TLS, mTLS) và chứng thư thiết bị cho thiết bị đầu cuối;
- kiểm soát truy cập dựa trên vai trò (Role-Based Access Control, RBAC) cùng phạm vi theo đơn vị chấp nhận thanh toán/đơn vị thuê hệ thống (merchant/tenant scope);
- xác thực đa yếu tố (Multi-Factor Authentication, MFA) cho quản trị viên, người vận hành và giao diện khách hàng theo phạm vi PDF tr. 33;
- cơ chế người tạo-người duyệt (maker-checker) cho định tuyến, giá vé, hoàn tiền và thông tin xác thực;
- thông báo gọi ngược có chữ ký, dấu thời gian, số dùng một lần và chống phát lại (signed webhook, timestamp, nonce, replay protection);
- giới hạn tần suất (rate limit) theo đơn vị thuê hệ thống/thiết bị.

## 42.2. Dữ liệu (Data)

- Không ghi nhật ký số tài khoản chính (Primary Account Number, PAN), mã xác minh thẻ (Card Verification Value, CVV), dữ liệu track, số định danh cá nhân (Personal Identification Number, PIN) hoặc mã mật mã giao dịch (cryptogram);
- mã hóa cấp trường (field-level encryption) cho dữ liệu nhạy cảm;
- token có phạm vi theo đơn vị chấp nhận thanh toán (merchant-scoped token);
- tách miền danh tính, vận tải công cộng và thanh toán bằng mã nội bộ (internal ID);
- chính sách lưu giữ (retention policy) cho lịch sử hành trình và nhật ký thanh toán;
- dấu vết kiểm toán bất biến (immutable audit trail).

> PDF tr. 191 yêu cầu dữ liệu Mastercard không tiếp xúc (Mastercard Contactless) nhạy cảm không được lưu sau khi cấp phép; PDF tr. 192 yêu cầu tách dữ liệu này khỏi các hệ thống không cần dùng càng sớm càng tốt. Quy tắc “không ghi nhật ký (log)” ở trên là biện pháp kỹ thuật mạnh hơn được đề xuất để đáp ứng yêu cầu đó.

## 42.3. Bí mật/khóa (Secret/Key)

- kho bí mật (vault) và hệ thống quản lý khóa (Key Management System, KMS);
- mô-đun bảo mật phần cứng (Hardware Security Module, HSM) là **[Đề xuất kỹ thuật]**; PDF tr. 31 chỉ nêu KMS, không nêu HSM;
- xoay vòng khóa/bí mật (rotation);
- kiểm soát kép/tách biệt tri thức (dual control/split knowledge) cho quy trình quản trị khóa (key ceremony);
- bí mật không xuất hiện lại trên giao diện người dùng (User Interface, UI) sau khi lưu;
- truy cập môi trường vận hành chính thức (production) theo cơ chế đúng lúc (Just-in-Time, JIT) và có kiểm toán.

---

# 43. Khả năng quan sát (Observability) và chỉ số vận hành đề xuất

## 43.1. Chỉ số đo lường (Metric) quan trọng

- Độ trễ quyết định chạm thẻ tại các phân vị p50/p95/p99;
- tỷ lệ quyết định mở cổng thành công;
- số thiết bị trực tuyến/ngoại tuyến (online/offline);
- tỷ lệ cấp phép thành công theo nhà cung cấp, số định danh ngân hàng (Bank Identification Number, BIN) và tổ chức thẻ (scheme);
- tỷ lệ hết thời gian chờ của nhà cung cấp và trạng thái chưa xác định (`UNKNOWN`);
- số kỳ tổng hợp đang tồn đọng chưa đóng (aggregation close backlog);
- tổng nợ tồn và tỷ lệ thu hồi;
- độ trễ phân phối danh sách từ chối (deny-list distribution lag);
- số lượng/giá trị đối soát không khớp;
- thời gian chờ quyết toán;
- số trường hợp phát hiện trùng lặp/phát lại;
- tỷ lệ triển khai cấu hình thành công (config rollout success).

## 43.2. Tương quan vết (Trace Correlation)

Mọi nhật ký/sự kiện cần các mã định danh:

| Mã định danh | Dùng để liên kết |
|---|---|
| `trace_id` | Toàn bộ vết xử lý phân tán |
| `request_id` | Một yêu cầu vào hệ thống |
| `correlation_id` | Các thông điệp thuộc cùng một luồng nghiệp vụ |
| `merchant_id` | Đơn vị chấp nhận thanh toán |
| `service_id` | Dịch vụ đang xử lý |
| `terminal_id` | Thiết bị đầu cuối |
| `journey_id` | Hành trình |
| `aggregation_id` | Chu kỳ gom |
| `payment_order_id` | Lệnh thanh toán |
| `payment_attempt_id` | Lần gọi thanh toán |
| `provider_transaction_id` | Giao dịch tại nhà cung cấp |

Không đưa thông tin xác thực thanh toán vào ngữ cảnh truyền kèm của vết (trace baggage).

---

# 44. Chiến lược kiểm thử (Test Strategy)

## 44.1. Kiểm thử đơn vị (Unit Test)

- Tính giá vé (fare calculation);
- ghép hành trình (journey matching);
- chiến lược định tuyến (routing strategy);
- quy tắc rủi ro (risk rule);
- phân loại mã phản hồi (response-code classification);
- chuyển trạng thái (state transition);
- lịch thử lại (retry schedule);
- ghép đối soát (reconciliation matching).

## 44.2. Kiểm thử tích hợp (Integration Test)

- Môi trường thử nghiệm MPGS (MPGS sandbox);
- bộ mô phỏng NAPAS/tổ chức thanh toán (acquirer);
- thông báo gọi ngược/webhook bị trùng hoặc sai thứ tự (duplicate/out-of-order);
- hết thời gian chờ, truy vấn trạng thái và hoàn nguyên giao dịch (timeout/inquiry/reversal);
- đối soát bằng tệp;
- mTLS thiết bị và thông điệp có chữ ký;
- phân phối phiên bản danh sách/hồ sơ.

## 44.3. Kịch bản kiểm thử đầu-cuối (End-to-End) tối thiểu

1. Chạm vào/chạm ra và ghi nhận tiền thành công;
2. lần chạm đầu tiên bị từ chối cấp phép;
3. cho phép vào theo cơ chế cấp phép trì hoãn, sau đó giao dịch bị từ chối;
4. thiếu lần chạm ra;
5. tổng hợp nhiều hành trình;
6. ghi nhận tiền hết thời gian chờ nhưng truy vấn xác nhận thành công;
7. thu nợ thành công và gỡ khỏi danh sách từ chối;
8. thu nợ bị từ chối nhưng được phép thử lại;
9. đủ điều kiện áp dụng rủi ro lượt đi đầu tiên/giới hạn trách nhiệm chia sẻ (First Ride Risk/Shared Liability Limit, FRR/SLL);
10. lỗi kỹ thuật không đưa thẻ vào danh sách từ chối;
11. thiết bị đầu cuối ngoại tuyến tải dữ liệu lên lại;
12. chạm thẻ trùng lặp hoặc phát lại thông điệp;
13. thử truy cập chéo đơn vị thuê hệ thống;
14. đối soát lệch khi chỉ phía nội bộ hoặc chỉ phía nhà cung cấp có giao dịch;
15. quay lui phiên bản cấu hình (config version rollback).

## 44.4. Kiểm thử hiệu năng/hiện trường (Performance/Field Test)

- Tốc độ chạm thẻ cực đại tại giờ cao điểm;
- độ trễ quyết định mở cổng tại phân vị p99;
- mất kết nối bộ tập trung (concentrator);
- tải đồng thời danh sách xuống số lượng thiết bị đầu cuối theo kết quả sizing/yêu cầu phi chức năng đã chốt;
- chuyển đổi dự phòng của bộ môi giới thông điệp/cơ sở dữ liệu (broker/database failover);
- sai lệch đồng hồ (clock drift);
- xoay vòng chứng thư (certificate rotation);
- tệp quyết toán dung lượng lớn.

---

# 45. Danh sách công việc triển khai (Backlog) rút ra từ PDF tr. 188-194

> **[Theo PDF]** Mục này giữ nguyên phạm vi và các điều kiện bắt buộc/khuyến nghị trên PDF tr. 188-194. Các câu được diễn đạt lại bằng tiếng Việt nhưng không biến phần ghi chú của PDF thành hợp đồng API (API contract) chi tiết.

## 45.1. Quản lý giá vé (Fare Management) - PDF tr. 188-190

1. **Phát triển tài khoản vận tải công cộng (transit) cho khách hàng** (PDF tr. 188).
2. **Phát triển quản lý danh sách** gồm danh sách từ chối (Deny List), danh sách thu hồi nợ (Debt Recovery List), danh sách rủi ro lượt đi đầu tiên (First Ride Risk List, FRR List), danh sách xác minh không nợ (Zero Debt Recovery List) và danh sách hoàn nguyên xác minh không nợ (Zero Debt Recovery Reversal List) (PDF tr. 188).
   - Đưa thẻ vào danh sách từ chối và phân phối đến thiết bị đầu cuối hoặc hệ thống trung gian (middle office) trong vòng 60 phút sau khi ngân hàng phát hành (issuer) từ chối cấp phép.
   - Hệ thống hậu kiểm nên không đưa thẻ vào danh sách từ chối nếu giao dịch bị từ chối vì lý do kỹ thuật (`should not` trong PDF).
   - Nên liên kết mục danh sách từ chối/danh sách cho phép (deny-list/whitelist entry) với tham chiếu tài khoản thanh toán (Payment Account Reference, PAR) nếu có (`should` trong PDF).
3. **Phát triển API/chức năng thu hồi nợ, FRR và xác minh không nợ** (PDF tr. 188).
   - Nếu phản hồi cấp phép trả về số tài khoản chính (Primary Account Number, PAN), phải dùng PAN đó cho giao dịch thu nợ không xuất trình thẻ (Card-Not-Present, CNP).
   - Sau khi ngân hàng phát hành chấp thuận cấp phép thu nợ, phải gỡ thẻ khỏi danh sách từ chối và phân phối thay đổi đến thiết bị đầu cuối/hệ thống trung gian trong vòng 60 phút.
4. **Phát triển thu hồi nợ tự động** (Automated Debt Recovery) (PDF tr. 189).
   - Gỡ thẻ khỏi tiến trình thu nợ tự động ngay sau khi ngân hàng phát hành chấp thuận thu nợ.
   - Nên tự động lập lịch công việc thu nợ; số lần thử và khoảng cách giữa các lần thử nên cấu hình được và được đánh giá lại cùng Mastercard/ngân hàng phát hành địa phương (`should` trong PDF).
   - Mastercard khuyến nghị tối đa ba lần thử thu nợ mỗi tuần kể từ khi phát hiện nợ.
   - Nên không thử vô hạn; nên dừng khi hệ thống xác định khoản nợ không thể thu hồi (`should not` trong PDF).
5. **Phát triển kênh để hành khách chủ động thu xếp trả nợ** gồm trang web/ứng dụng (website/app), tổng đài, quầy dịch vụ và thiết bị đầu cuối vận tải công cộng (transit terminal) (PDF tr. 189).
   - Nên chỉ chấp nhận chính tài khoản thanh toán của thẻ đang nằm trong danh sách từ chối để trả khoản nợ đó (`should` trong PDF).
   - Nếu hành khách trả bằng phương thức/tài khoản khác, Mastercard khuyến nghị chỉ gỡ thẻ sau một cấp phép giá trị danh nghĩa thành công (successful nominal authorization).
6. **Phát triển lịch sử giao dịch trên ứng dụng khách hàng** (PDF tr. 190).
   - Lưu chi tiết hành trình đã tổng hợp như ngày, địa điểm và giá vé; cung cấp lịch sử theo yêu cầu hành khách trong tối thiểu 120 ngày.
   - **[Cần xác nhận]** PDF tr. 190 còn ghi câu không hoàn chỉnh “PAYG, are not displayed”; không suy diễn yêu cầu này cho đến khi khách hàng/Mastercard làm rõ.
7. **Hệ thống kiểm soát viên nên có khả năng** xác minh theo thời gian thực thẻ đã được ghi nhận vào hệ thống (check-in) hay chưa (`should` tại PDF tr. 190).
8. **Phát triển bộ API giao tiếp cho quản lý giá vé** (PDF tr. 190).
9. **Phát triển định giá vé** qua API với hệ thống quản lý vận tải công cộng (transit management system), cấu hình thủ công nhiều loại giá vé và tính giá theo loại vé (PDF tr. 190).
10. **Phát triển xử lý thanh toán giá vé theo mô hình vận tải công cộng** (PDF tr. 190).

## 45.2. Xử lý giao dịch (Transaction Processing) - PDF tr. 191-192

1. **Phát triển mô-đun thu thập dữ liệu giao dịch tuân thủ PCI DSS** (PDF tr. 191).
   - Thu mọi giao dịch từ mọi thiết bị đầu cuối tại lúc vào và lúc ra nếu có; gồm mã thay thế PAN (PAN token), mã mật mã ứng dụng (application cryptogram), tuyến xe buýt, điểm dừng, ngày, giờ và mã giao dịch.
   - Nên thu thêm dữ liệu của lần kiểm tra điều kiện vào hệ thống không thành công để phân tích mẫu lỗi (`should` trong PDF).
   - Theo Tiêu chuẩn bảo mật dữ liệu ngành thẻ thanh toán (Payment Card Industry Data Security Standard, PCI DSS), không lưu dữ liệu Mastercard Contactless nhạy cảm sau khi cấp phép.
   - Mô-đun phải thu dữ liệu chip theo tiêu chuẩn EMV.
2. **Phát triển API nội bộ và API MPGS cho thanh toán thẻ** (PDF tr. 191).
3. **Phát triển mô-đun tổng hợp và quản lý rủi ro** (Aggregation & Risk Management) (PDF tr. 191).
   - Có thể đóng kỳ tổng hợp sau số hành trình định trước hoặc áp hạn mức thấp hơn cho người vi phạm lặp lại; hành động phải khác nhau theo quy tắc từng tổ chức thẻ.
   - Phải gửi cấp phép trực tuyến với giá trị danh nghĩa khi thẻ/thiết bị chưa có kỳ tổng hợp đang hoạt động.
   - Để có bảo vệ truy hoàn Mastercard, tổng tiền tối đa không vượt hạn mức giao dịch vận tải không tiếp xúc được gom của thị trường (Contactless Transit Aggregated Limit); PDF khuyến nghị đặt hạn mức thấp hơn mức này.
   - Kỳ tổng hợp Mastercard tối đa 14 ngày kể từ lần chạm đầu tiên.
   - Gửi yêu cầu cập nhật bộ đếm giao dịch ứng dụng (Application Transaction Counter, ATC) với giá trị mới nhất ít nhất một lần sau mỗi 20 lần thẻ được dùng kể từ lần cấp phép/cập nhật ATC gần nhất.
4. **Phát triển mã hóa, giải mã và lưu giao dịch** (Encrypt, Decrypt and Transaction Storage) (PDF tr. 192).
   - Thành phần xử lý thanh toán nhận dữ liệu Mastercard không tiếp xúc, dựng thông điệp tài chính và gửi cho ngân hàng thanh toán.
   - Nên tách dữ liệu Mastercard không tiếp xúc khỏi các hệ thống không cần dùng càng sớm càng tốt (`should` trong PDF).
   - Giải mã dữ liệu nếu cần, trích PAN và chia sẻ với kho dữ liệu thẻ (Card Data Vault) cùng mã thay thế vận tải công cộng (transit token) nếu có dùng mã thay thế (token).

## 45.3. Ứng dụng thiết bị đầu cuối và quản lý thiết bị - PDF tr. 193

- Phát triển ứng dụng/dịch vụ trên thiết bị đầu cuối: dịch vụ thanh toán, thanh toán bằng mã QR (Quick Response - QR) và trạng thái thiết bị.
- Phát triển các mô-đun quản lý thiết bị (Device Management).

> **[Theo PDF - ngoài phạm vi PDF tr. 188-194]** Việc triển khai ứng dụng, hồ sơ và danh sách xuống thiết bị có căn cứ tại PDF tr. 49, không phải PDF tr. 193. Chứng nhận thiết bị đầu cuối thuộc PDF tr. 194.

## 45.4. Chứng nhận vận tải công cộng (Transit Certification) - PDF tr. 194

```mermaid
flowchart LR
    A["Tạo MSO mới cho vận tải công cộng"] --> B["Trao đổi định giá, tiếp nhận đơn vị chấp nhận thanh toán và chứng nhận thiết bị đầu cuối"]
    B --> C["Ký hợp đồng kinh doanh cho đơn vị chấp nhận thanh toán vận tải công cộng"]
    C --> D["Hoàn thành thủ tục chứng nhận thiết bị đầu cuối"]
    D --> E["Hoàn thành thiết lập cần thiết cho kiểm thử"]
    E --> F["Cấu hình đơn vị chấp nhận thanh toán vận tải công cộng thử nghiệm trên MSO"]
    F --> G["Kiểm thử giao dịch vận tải công cộng trong môi trường kiểm thử (TEST)"]
    G --> H["Hoàn thành chứng nhận thiết bị đầu cuối"]
    H --> I["Xác nhận hoàn tất kiểm thử"]
    I --> J["Chuyển sang môi trường vận hành chính thức"]
```

> PDF tr. 194 không giải nghĩa `MSO` hoặc `ATG`; phải xác nhận với ngân hàng thanh toán/Mastercard thay vì tự mở rộng hai chữ viết tắt này. Các bước mở dự án MPGS, kiểm thử API/tệp `DCF` **[Cần xác nhận: PDF không giải nghĩa DCF]** và thí điểm (pilot) nằm ở PDF tr. 39, không thuộc luồng PDF tr. 194 ở trên.

---

# 46. Lộ trình phát triển đề xuất

> **[Đề xuất kỹ thuật]** PDF không quy định lộ trình theo các giai đoạn dưới đây. Đây là cách chia nhỏ phạm vi để lập kế hoạch phát triển và phải được điều chỉnh sau khi chốt yêu cầu.

```mermaid
flowchart LR
    P0[Giai đoạn 0<br/>Khảo sát và tuân thủ]
    P1[Giai đoạn 1<br/>Lõi chạm thẻ, hành trình và giá vé]
    P2[Giai đoạn 2<br/>Thanh toán qua một nhà cung cấp]
    P3[Giai đoạn 3<br/>Tổng hợp và nợ cước]
    P4[Giai đoạn 4<br/>Định tuyến đa nhà cung cấp]
    P5[Giai đoạn 5<br/>Chứng nhận và thí điểm]
    P6[Giai đoạn 6<br/>Tài chính, mở rộng và tối ưu]

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

| Giai đoạn (Phase) | Sản phẩm bàn giao (Deliverable) |
|---|---|
| 0 | Tài liệu yêu cầu nghiệp vụ (Business Requirements Document, BRD), đặc tả yêu cầu phần mềm (Software Requirements Specification, SRS), luồng tiền, luồng dữ liệu, phạm vi PCI và xác nhận của tổ chức thẻ/tổ chức thanh toán (acquirer) |
| 1 | Danh tính thiết bị, sổ ghi chạm thẻ, hành trình, chính sách giá vé và bảng điều khiển vận hành |
| 2 | Mô hình mã thay thế (token)/tham chiếu, lệnh/lần thử thanh toán, bộ kết nối MPGS và đối soát cơ bản |
| 3 | Tổng hợp PAYG/MTT, danh sách từ chối, thu hồi nợ và hỗ trợ hành khách |
| 4 | Định tuyến nhiều MID/nhiều cổng thanh toán, tình trạng, phí và kiểm soát rủi ro |
| 5 | Chứng nhận EMV/thiết bị đầu cuối/nhà cung cấp và thí điểm hiện trường |
| 6 | Quyết toán đầy đủ, phân bổ doanh thu, kho dữ liệu (Data Warehouse, DWH), tối ưu gian lận, khôi phục sau thảm họa/tính sẵn sàng cao (Disaster Recovery/High Availability, DR/HA) |

---

# 47. Những câu hỏi bắt buộc phải chốt với khách hàng

> **[Đề xuất kỹ thuật]** Đây là danh sách câu hỏi làm rõ, không phải các quyết định đã có trong PDF.

## 47.1. Nghiệp vụ (Business) và pháp lý

1. Đơn vị đứng tên chấp nhận thanh toán (Merchant of Record) là ai?
2. Ai sở hữu mã đơn vị chấp nhận thanh toán (Merchant ID, MID) và tài khoản nhận tiền quyết toán (settlement)?
3. Ai chịu truy hoàn, giá vé chưa thu và tổn thất FRR/SLL (chargeback, unpaid fare, FRR/SLL loss)?
4. Trung tâm thanh toán (Payment Hub) có giữ/chuyển tiền hay chỉ điều phối (orchestration)?
5. Ai xuất hóa đơn?
6. Phân bổ doanh thu (revenue partition) giữa nhiều đơn vị vận hành (operator) như thế nào?

## 47.2. Giá vé/hành trình (Fare/Journey)

1. Giá vé cố định/theo quãng đường/theo thời gian/theo vùng (flat/distance/time/zone fare)?
2. Xử lý thế nào khi thiếu lần chạm vào/chạm ra (missing tap-in/tap-out)?
3. Thời lượng hành trình tối đa (maximum journey duration)?
4. Quy tắc chuyển tuyến và trần giá vé theo ngày/tuần (transfer, daily cap, weekly cap)?
5. Khi cấu hình giá vé không khả dụng, cổng mặc định mở hay đóng (fail-open/fail-close)?
6. Có hành khách ẩn danh hay cần tài khoản đã xác minh danh tính khách hàng (Know Your Customer, KYC)?

## 47.3. Thanh toán (Payment)

1. Tổ chức thanh toán/cổng thanh toán (acquirer/gateway) nào hỗ trợ ngữ cảnh giao dịch vận tải công cộng (transit)?
2. Giá trị danh nghĩa, hạn mức và kỳ tổng hợp (nominal amount, aggregation limit/period) là bao nhiêu?
3. Trình tự xác minh/cấp phép/ghi nhận tiền (verify/authorize/capture) chính thức cho từng tổ chức thẻ?
4. Ánh xạ mã phản hồi thành có thể thu hồi/không thể thu hồi/không thể yêu cầu bồi hoàn (recoverable/unrecoverable/not-claimable)?
5. Số lần và cửa sổ thử lại (retry count/window)?
6. Quy tắc và bằng chứng yêu cầu xử lý FRR/SLL (claim rule/evidence)?
7. Có hỗ trợ thông báo gọi ngược, truy vấn trạng thái và hoàn nguyên giao dịch (callback/inquiry/reversal) không?

## 47.4. Thiết bị (Device)

1. Mục tiêu độ trễ mở cổng (gate latency target)?
2. Thời gian ngoại tuyến (offline) tối đa?
3. Hệ điều hành thiết bị, phần tử bảo mật, mô-đun truy cập bảo mật và mô-đun bảo mật phần cứng (device OS, secure element, Secure Access Module/Hardware Security Module, SAM/HSM)? Đây là hạng mục cần xác nhận; PDF không nêu SAM/HSM.
4. Nhà cung cấp quản lý thiết bị di động và giao thức cập nhật (Mobile Device Management vendor/update protocol, MDM vendor/update protocol)?
5. Cơ chế đồng bộ đồng hồ (clock synchronization)?
6. Kích thước danh sách từ chối đầy đủ/phần thay đổi và cam kết mức dịch vụ phân phối (full/delta deny-list size, Service-Level Agreement, SLA)?

## 47.5. Yêu cầu phi chức năng (Non-Functional Requirements, NFR)

1. Số giao dịch mỗi giây (Transactions per Second, TPS) vào giờ cao điểm;
2. số ga/cổng/thiết bị xác thực (gate/validator);
3. độ sẵn sàng, mục tiêu thời gian khôi phục và mục tiêu điểm khôi phục (availability, Recovery Time Objective/Recovery Point Objective, RTO/RPO);
4. thời hạn lưu giữ dữ liệu (data retention);
5. phạm vi PCI DSS và bên sở hữu trách nhiệm chứng nhận;
6. giám sát, trung tâm vận hành an ninh và ứng phó sự cố (monitoring, Security Operations Center, SOC, incident response);
7. kiểm thử khôi phục sau thảm họa và lịch chứng nhận của tổ chức thẻ (DR test/scheme certification timeline).

---

# 48. Kết luận dành cho lập trình viên

> **[Diễn giải]** Cách nhóm hệ thống dưới đây là kết luận kiến trúc rút ra từ các mô-đun và luồng trong PDF, không phải tên bốn hệ thống được tài liệu gốc định nghĩa. Ba nguyên tắc kỹ thuật ở cuối mục là **[Đề xuất kỹ thuật]**.

Khi nhìn toàn bộ tài liệu, không nên nghĩ đây chỉ là “giao diện lập trình ứng dụng (API) thanh toán”. Đây là tổ hợp của bốn hệ thống:

1. **Bộ máy vận tải công cộng (Transit Engine):** chạm thẻ, hành trình, giá vé và tổng hợp;
2. **Bộ điều phối thanh toán (Payment Orchestrator):** định tuyến, rủi ro, cấp phép/ghi nhận tiền và bộ kết nối;
3. **Bộ máy nợ cước và vận hành (Debt and Operational Engine):** danh sách từ chối, thu hồi nợ, FRR/SLL và hỗ trợ;
4. **Nền tảng tài chính (Financial Platform):** lịch sử, đối soát, quyết toán và báo cáo.

Luồng quan trọng nhất cần giữ đúng là:

```mermaid
flowchart TD
    TAP[Chạm thẻ] --> LOCAL[Kiểm tra điều kiện cục bộ]
    LOCAL --> JOURNEY[Ghép hành trình]
    JOURNEY --> FARE[Tính giá vé / Gom giao dịch]
    FARE --> RISK[Đánh giá rủi ro]
    RISK --> PAYMENT[Xử lý thanh toán]
    PAYMENT --> STATE[Chuẩn hóa trạng thái]
    STATE --> RESULT{Thanh toán thất bại<br/>đã được xác nhận?}
    RESULT -->|Có và đã phát sinh giá vé| DEBT[Nợ cước / Danh sách từ chối]
    RESULT -->|Không| RECON[Đối soát]
    DEBT --> RECON
    RECON --> SETTLE[Quyết toán]
    SETTLE --> REPORT[Báo cáo]
```

Ba nguyên tắc kỹ thuật quyết định thành bại:

- **Không thu tiền hai lần (double charge):** dùng tính lũy đẳng, trạng thái `UNKNOWN`, truy vấn trạng thái và đối soát;
- **Không làm cổng chậm:** tách luồng thời gian thực (real-time) khỏi hậu xử lý;
- **Không mở rộng phạm vi PCI:** mã hóa thay thế (tokenization), cô lập môi trường dữ liệu chủ thẻ (Cardholder Data Environment, CDE), KMS và che dữ liệu nhật ký. HSM là lựa chọn **[Đề xuất kỹ thuật]**, không phải năng lực (capability) được PDF nêu.

---

# PHỤ LỤC A - MẪU CẤU TRÚC MÃ NGUỒN (SOURCE CODE)

> **[Đề xuất kỹ thuật]** Cây thư mục dưới đây không có trong PDF. Tên thư mục là định danh kỹ thuật (identifier) nên được giữ nguyên; ý nghĩa lần lượt bao gồm ứng dụng, mô-đun nghiệp vụ, thành phần dùng chung, hạ tầng và tài liệu vận hành.

- **`payment-hub/`**
  - **`apps/`**
    - `public-api/`
    - `device-gateway/`
    - `merchant-portal-api/`
    - `workers/`
  - **`modules/`**
    - `merchant-config/`
    - `identity-access/`
    - `transit-journey/`
    - `fare-engine/`
    - `transaction-orchestration/`
    - `risk-engine/`
    - **`payment-connectors/`**
      - `mpgs/`
      - `napas/`
      - `acquirer-x/`
    - `debt-recovery/`
    - `deny-list/`
    - `device-management/`
    - `reconciliation/`
    - `reporting/`
  - **`shared/`**
    - `canonical-model/`
    - `security/`
    - `observability/`
    - `testing-fixtures/`
  - **`infrastructure/`**
    - `database/`
    - `messaging/`
    - `secrets/`
    - `deployment/`
  - **`docs/`**
    - `adr/`
    - `api/`
    - `data-model/`
    - `runbooks/`

---

# PHỤ LỤC B - DANH SÁCH KIỂM TRA RÀ SOÁT MÃ THANH TOÁN (PAYMENT CODE REVIEW CHECKLIST)

> **[Đề xuất kỹ thuật]** Danh sách kiểm tra (checklist) này được xây dựng để kiểm soát rủi ro triển khai, không phải danh sách kiểm tra chứng nhận chính thức trong PDF.

- [ ] Điểm cuối (endpoint) có bảo đảm tính lũy đẳng không?
- [ ] Chuyển trạng thái (state transition) có hợp lệ và nguyên tử (atomic) không?
- [ ] Khi hết thời gian chờ, giao dịch có vào `UNKNOWN` thay vì chuyển ngay sang `FAILED` không?
- [ ] Việc thử lại có thể tạo giao dịch thu tiền trùng lặp (duplicate charge) không?
- [ ] Có ghi PAN/CVV/dữ liệu EMV nhạy cảm vào nhật ký không?
- [ ] Phạm vi đơn vị thuê hệ thống (tenant scope) được lấy từ token hay đang tin dữ liệu máy khách truyền lên?
- [ ] Mã phản hồi của nhà cung cấp có được chuẩn hóa nhưng vẫn giữ mã gốc để tra soát không?
- [ ] Phiên bản cấu hình/quy tắc có được ghi cùng giao dịch không?
- [ ] Sự kiện có mã tương quan/mã nguyên nhân (correlation/causation ID) không?
- [ ] Đã kiểm thử thông báo gọi ngược sai thứ tự và trùng lặp (out-of-order/duplicate callback) chưa?
- [ ] Đối soát có thể sửa sai trạng thái do luồng trực tuyến ghi nhận không?
- [ ] Dấu vết kiểm toán có ghi người thay đổi định tuyến/giá vé/hoàn tiền không?
- [ ] Thông điệp thiết bị đầu cuối có chữ ký, số thứ tự và chống phát lại (signature, sequence, anti-replay) không?
- [ ] Trường nhạy cảm có chính sách lưu giữ/xóa dữ liệu không?

---


# PHỤ LỤC C - CHỈ MỤC CHI TIẾT 195 TRANG CỦA PDF

> **[Theo PDF]** Số trang dưới đây là số trang vật lý hiển thị trong PDF, không phải số thứ tự chương. Các lỗi, câu chưa hoàn chỉnh và dấu vết sao chép vốn có được ghi rõ tại từng dòng để đội phát triển không hiểu chúng là quy tắc đã được xác nhận.

| Trang | Nội dung |
|---:|---|
| 1 | Bìa Hệ thống quản lý đơn vị chấp nhận thanh toán (Merchant Management System) |
| 2 | Mô hình thanh toán thẻ bốn bên |
| 3 | Vai trò bốn bên, phát hành thẻ và chấp nhận thẻ (card issuing/card acceptance) |
| 4 | Ba bước cấp phép, bù trừ và quyết toán (Authorization, Clearing, Settlement) |
| 5 | Các bên liên quan chính (key stakeholders) trong giao dịch thẻ |
| 6 | Mục lục luồng giao dịch qua MPMS |
| 7 | Giao dịch POS không tiếp xúc qua máy chủ thanh toán bên chấp nhận (contactless POS through acquiring host) |
| 8 | Luồng thương mại điện tử (e-commerce) qua MPGS/NAPAS/tổ chức thẻ |
| 9 | Giao dịch POS không tiếp xúc qua MPGS |
| 10 | Vai trò kỹ thuật/kinh doanh/vận hành (TECH/BIZ/OPS) của MPMS |
| 11 | Mục lục các mô-đun chức năng (functional modules) |
| 12 | Sơ đồ chín mô-đun MPMS |
| 13 | Sơ đồ tích hợp giữa các mô-đun và cổng bên ngoài (external gateway) |
| 14 | Mục lục quản lý đơn vị chấp nhận thanh toán (Merchant Management) |
| 15 | Tổng quan nhóm đơn vị chấp nhận thanh toán/dịch vụ/thiết bị đầu cuối (Merchant/Service/Terminal, MST), quản lý tài khoản và khách hàng thân thiết/khuyến mại (Account, Loyalty/Promotion) |
| 16 | Chi tiết hồ sơ đơn vị chấp nhận thanh toán/dịch vụ/định tuyến (Merchant/Service/Routing Profile) |
| 17 | Chi tiết quản lý tài khoản (Account Management) |
| 18 | Chi tiết khách hàng thân thiết và khuyến mại (Loyalty & Promotion) |
| 19 | Mục lục quản lý giao dịch (Transaction Management) |
| 20 | Tổng quan xử lý giao dịch/rủi ro/thanh toán (Transaction/Risk/Payment Processing) |
| 21 | Tích hợp quản lý giao dịch với quản lý đơn vị chấp nhận thanh toán và vận hành |
| 22 | Mục lục quản lý vận hành (Operation Management) |
| 23 | Tổng quan tài chính/lịch sử/báo cáo (Financial/Historical/Reporting) |
| 24 | Tích hợp các mô-đun vận hành |
| 25 | Mục lục chức năng xử lý giao dịch |
| 26 | Khái niệm xử lý/rủi ro/định tuyến/cổng thanh toán |
| 27 | Mười lăm nhóm cấu hình và đồng bộ (configuration and synchronization) |
| 28 | Luồng giao dịch đầu-cuối (end-to-end) qua MPMS |
| 29 | Các kịch bản định tuyến theo cổng thanh toán/MID/ngân hàng thanh toán (acquirer) |
| 30 | Quy tắc rủi ro: danh sách và tần suất giao dịch (list/velocity) |
| 31 | Cổng giao diện lập trình ứng dụng (API)/ISO 8583, hệ thống quản lý khóa (KMS), kho mã thay thế/dữ liệu thẻ (token/card vault) |
| 32 | Kế toán, đối soát và tài chính khách hàng thân thiết/khuyến mại |
| 33 | Giao diện đơn vị chấp nhận thanh toán/khách hàng |
| 34 | Mục lục thương mại điện tử MPGS |
| 35 | Trang thanh toán do MPGS cung cấp/phiên thanh toán do MPGS lưu trữ/thanh toán trực tiếp (Hosted Checkout/Hosted Session/Direct Payment) |
| 36 | API và các loại giao dịch được hỗ trợ |
| 37-38 | Luồng mẫu xác thực 3DS và xác minh thẻ |
| 39 | Các công việc triển khai MPGS |
| 40 | Mục lục hệ thống thu soát vé tự động (Automated Fare Collection, AFC) |
| 41 | Khái niệm AFC năm lớp |
| 42 | Lớp 1 - phương tiện chứa giá trị vé (fare media) |
| 43 | Lớp 2-3 - thiết bị và bộ tập trung (concentrator) |
| 44 | Lớp 4-5 - hệ thống hậu đài và trung tâm bù trừ (back office/clearing house) |
| 45 | Ánh xạ MPMS với AFC |
| 46 | Mục lục phát triển MPMS cho vận tải công cộng (transit) |
| 47 | Kiến trúc mở rộng quản lý giá vé/thiết bị (Fare/Device Management) |
| 48 | Cấu hình giá vé, thanh toán vé và các danh sách vận hành |
| 49 | Quản lý/giám sát thiết bị (device management/monitoring) |
| 50 | Ứng dụng thiết bị đầu cuối, thanh toán, QR, GPS và theo dõi ga |
| 51 | Trình tự API vận tải công cộng bổ sung |
| 52 | Mục lục mô hình thanh toán vận tải công cộng vòng mở (open-loop transit) |
| 53 | Luồng thanh toán vòng mở bằng thẻ EMV |
| 54 | Mô hình giống bán lẻ Mastercard và giao dịch biết trước giá vé Visa (Retail-like/Known Fare Transaction, KFT) |
| 55 | Tổng quan mô hình Mastercard giống bán lẻ cho xe buýt: cấp phép thời gian thực/trì hoãn |
| 56 | Tổng quan Visa KFT xe buýt với cấp phép trì hoãn |
| 57 | Mastercard trả theo mức sử dụng và Visa giao dịch vận tải/di chuyển (Pay As You Go/Mobility and Transport Transaction, PAYG/MTT) |
| 58 | Mastercard trả tiền theo lượt đi (Pay As You Go, PAYG) cho xe buýt |
| 59 | Visa MTT cho xe buýt; **bất thường nguồn:** có điều kiện “cấp phép danh nghĩa thành công” sao chép từ PAYG dù luồng dùng `VERIFY` 0 đồng |
| 60 | Mastercard trả tiền theo lượt đi (Pay As You Go, PAYG) cho metro |
| 61 | Visa giao dịch di chuyển và vận tải (Mobility & Transport Transaction, MTT) cho metro; **bất thường nguồn:** có điều kiện cấp phép danh nghĩa sao chép từ PAYG |
| 62 | Mục lục thu hồi nợ/FRR/SLL |
| 63 | Tổng quan vòng đời nợ (debt lifecycle) |
| 64 | Các kênh thu hồi nợ (debt collection channels) |
| 65 | Khái niệm rủi ro lượt đi đầu tiên/giới hạn trách nhiệm chia sẻ (FRR/SLL) |
| 66 | Mục lục Mastercard cho xe buýt |
| 67 | Phạm vi triển khai Mastercard cho xe buýt |
| 68-72 | Mô hình giống bán lẻ với cấp phép thời gian thực: luồng thành công/thất bại và điểm cần chú ý |
| 73-77 | Mô hình giống bán lẻ với cấp phép trì hoãn: luồng thành công/thất bại và điểm cần chú ý |
| 78-83 | Trình tự PAYG và điểm cần chú ý về API |
| 84-89 | Thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo và phân loại mã phản hồi (Merchant-Initiated Debt Recovery, MIDR) |
| 90-92 | Trình tự FRR và điểm cần chú ý về API |
| 93-98 | Xác minh không nợ qua tổng đài ngân hàng thanh toán (Zero Debt Recovery) |
| 99 | Mục lục Visa cho xe buýt |
| 100 | Phạm vi triển khai Visa cho xe buýt |
| 101-105 | KFT với cấp phép thời gian thực |
| 106-110 | KFT với cấp phép trì hoãn |
| 111-116 | Visa MTT cho xe buýt với `VERIFY` 0 đồng |
| 117 | **Bất thường trong nguồn:** mô tả ODA/fDDA nhưng chứa tham số cấp phép danh nghĩa và trường PAYG; không dùng các trường này làm hợp đồng Visa |
| 118-122 | Thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo của Visa |
| 123 | Mở đầu phần hạn mức trách nhiệm chia sẻ (Shared Liability Limit, SLL) |
| 124-125 | **Bất thường trong nguồn:** tiêu đề SLL nhưng luồng, danh sách, số tiền và trường API vẫn dùng FRR/`FIRST_RIDE_RISK` của Mastercard; không coi đây là hợp đồng Visa đã được xác nhận |
| 126-131 | Xác minh không nợ của Visa |
| 132 | Mục lục Mastercard cho metro |
| 133 | Phạm vi Mastercard cho metro |
| 134-141 | Trình tự Mastercard trả tiền theo lượt đi (PAYG) cho metro |
| 142 | Điểm cần chú ý của PAYG; **bất thường trong nguồn:** phần metro lại ghi `transportationMode = URBAN_BUS` |
| 143-148 | Thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo (MIDR) cho Mastercard metro |
| 149-151 | Rủi ro chuyến đi đầu tiên (FRR) cho Mastercard metro |
| 152-158 | Xác minh không nợ cho Mastercard metro |
| 159 | Mục lục Visa cho metro |
| 160 | Phạm vi Visa cho metro |
| 161-169 | Trình tự Visa giao dịch di chuyển và vận tải (MTT) cho metro; **bất thường nguồn:** tr. 168 có điều kiện cấp phép danh nghĩa sao chép từ PAYG, không dùng điều kiện này cho Visa |
| 170 | **Bất thường trong nguồn:** nằm trong chương Visa Metro nhưng là slide `PAY AS YOU GO (PAYG) - HIGHLIGHTING`, chứa nội dung Mastercard/PAYG; cần tổ chức thẻ/ngân hàng thanh toán xác nhận trước khi dùng |
| 171-173 | Thu hồi nợ do đơn vị chấp nhận thanh toán khởi tạo (MIDR) cho Visa metro; tr. 172 ghi 4 lần/14 ngày và SLL |
| 174-176 | **Bất thường trong nguồn:** tr. 174-175 sao chép bảng Mastercard với FRR và tối thiểu 9 lần/45 ngày; tr. 176 trộn trường PAYG/mô hình giống bán lẻ; không dùng làm chính sách Visa khi chưa xác nhận |
| 177-179 | **Bất thường trong nguồn:** trang 177 ghi FRR; trang 178-179 ghi SLL nhưng vẫn dùng `FRR amount`, `First Ride Risk List`, `FRR for PAYG` và `transportationMode = URBAN_BUS`; không coi đây là quy tắc Visa Metro đã được xác nhận |
| 180-186 | Xác minh không nợ cho Visa Metro |
| 187 | Trang phân cách chương 17: triển khai thanh toán vận tải công cộng vòng mở cho metro qua MPGS |
| 188-189 | Danh sách công việc quản lý giá vé và yêu cầu vận hành |
| 190 | Lịch sử hành trình, hệ thống kiểm soát viên, API/định giá/thanh toán giá vé; **bất thường trong nguồn:** câu `PAYG, are not displayed` chưa hoàn chỉnh |
| 191-192 | Danh sách công việc xử lý giao dịch và yêu cầu PCI/tổng hợp |
| 193 | Danh sách công việc ứng dụng thiết bị đầu cuối và quản lý thiết bị |
| 194 | Công việc chứng nhận vận tải công cộng (transit) |
| 195 | Phần sinh trắc học chờ cập nhật sau thảo luận (biometric placeholder) |

> **Tên viết tắt chưa được nguồn giải nghĩa:** PDF không mở rộng `MSO` hoặc `ATG`; cần xác nhận với ngân hàng thanh toán/Mastercard. PDF cũng dùng tên MPMS chưa nhất quán: trang 1 và 10 ghi “Merchant Management System”, còn trang 6 ghi “Merchant Payment Management System”.

---

# PHỤ LỤC D - KẾT LUẬN DIỄN GIẢI CHO TRUNG TÂM THANH TOÁN METRO (PAYMENT HUB METRO)

> **[Diễn giải]** PDF không trực tiếp đặt tên hay định nghĩa một sản phẩm “Trung tâm thanh toán metro (Payment Hub Metro)”. Phần dưới đây tổng hợp các năng lực (capability) rải rác trong tài liệu; cách đóng gói thành nền tảng và các công nghệ bổ sung là **[Đề xuất kỹ thuật]**.

Từ tài liệu này, Trung tâm thanh toán metro nên được định nghĩa là một **nền tảng điều phối thanh toán và vận hành vận tải công cộng (Transit Payment Orchestration and Operations Platform)**, tối thiểu gồm:

1. Quản lý đơn vị chấp nhận thanh toán, đơn vị vận hành, dịch vụ, MID và mã thiết bị đầu cuối (Terminal ID, TID) - căn cứ PDF tr. 12-18 và 47-50.
2. Định tuyến nhiều ngân hàng thanh toán/nhiều cổng thanh toán - PDF tr. 29.
3. Quy tắc rủi ro và phân phối danh sách từ chối - PDF tr. 30, 48 và 188.
4. Xử lý giao dịch vận tải công cộng (transit) theo EMV - PDF tr. 50 và 191-192.
5. Quản lý giá vé, hành trình và kỳ tổng hợp - PDF tr. 48, 57-61 và 134-169.
6. Bộ chuyển đổi cho Mastercard PAYG và Visa MTT trong phạm vi metro - PDF tr. 60-61 và 134-169. Visa KFT thuộc phạm vi xe buýt tại PDF tr. 99-110, không mặc nhiên thuộc trung tâm thanh toán metro (Payment Hub Metro).
7. Thu hồi nợ, FRR/SLL và xác minh không nợ - PDF tr. 62-65, 84-98, 118-131, 143-158 và 171-186.
8. Mã thay thế (token), PAR, hàm băm PAN và kho dữ liệu thẻ - PDF tr. 31, 48, 188 và 191-192.
9. Tích hợp hệ thống quản lý khóa (KMS) - PDF tr. 31. HSM là **[Đề xuất kỹ thuật]**, không được PDF nêu.
10. Tích hợp thiết bị đầu cuối và quản lý thiết bị di động (Mobile Device Management, MDM) - PDF tr. 49-50 và 193.
11. Đối soát, quyết toán và phân bổ doanh thu - PDF tr. 23-24, 32 và 44.
12. Giao diện/cổng cho đơn vị chấp nhận thanh toán và khách hàng, thiết bị kiểm soát viên và dịch vụ cho đơn vị vận hành (operator) - PDF tr. 33, 43-44 và 190; cách tách thành bốn cổng thông tin (portal) riêng là **[Đề xuất kỹ thuật]**.
13. Giám sát và chứng nhận - PDF tr. 33, 39, 49 và 194. Kiểm toán, cảnh báo và bộ bằng chứng chứng nhận (audit, alerting, certification evidence) là **[Đề xuất kỹ thuật]**.

**Bước tiếp theo đề xuất:** chuyển tài liệu thành bộ sản phẩm bàn giao gồm tài liệu yêu cầu nghiệp vụ (Business Requirements Document - BRD) -> mô hình miền (Domain Model) -> máy trạng thái (State Machine) -> đặc tả API (API Specification) -> kiến trúc logic (Logical Architecture) -> kiến trúc bảo mật (Security Architecture) -> yêu cầu phi chức năng và ước lượng quy mô (NFR/Sizing) -> kế hoạch chứng nhận và triển khai (Certification & Rollout Plan).
