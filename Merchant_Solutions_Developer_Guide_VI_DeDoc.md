# BỘ TÀI LIỆU HƯỚNG DẪN KỸ THUẬT VÀ LẬP TRÌNH - MERCHANT SOLUTIONS (MPMS, MPGS, AFC & OPEN-LOOP TRANSIT)

> **Ghi chú tài liệu & Trích dẫn nguồn:** Tài liệu này được viết lại theo ngôn ngữ tiếng Việt dễ đọc, tự nhiên. Tất cả các nội dung đều đi kèm **Vị trí trích dẫn chi tiết trong file PDF gốc (`Merchant solutions.pdf` - 195 trang)** để bạn có thể mở PDF tra cứu đối chiếu nhanh chóng bất kỳ lúc nào. Tất cả các thuật ngữ quốc tế và viết tắt đều được giữ nguyên trong ngoặc tròn `()`.

---

## 0. Lộ Trình Đọc Nhanh Dành Cho Kỹ Sư

Toàn bộ tài liệu gốc 195 trang được chia theo lộ trình 3 bước sau:

### Bước 1: Nắm Bức Tranh Tổng Thể (High-Level Overview)
- **Các chương trong PDF:** Chương 1 (Trang 1-5), Chương 2 (Trang 6-10), Chương 3 (Trang 11-13), Chương 4 (Trang 14-18), Chương 5 (Trang 19-21).
- **Mục tiêu đạt được:** 
  - Nắm rõ các bên tham gia: Đơn vị chấp nhận thanh toán (Merchant), Ngân hàng thanh toán (Acquirer), Ngân hàng phát hành (Issuer), Chủ thẻ (Cardholder).
  - Xác định vị trí của Hệ thống Quản lý Thanh toán (Merchant Payment Management System - MPMS).
  - Phân biệt sự khác nhau giữa Thanh toán Bán lẻ (Retail Payment) và Thanh toán Giao thông (Transit Payment / Tap-in & Tap-out).
  - Hiểu lý do vì sao cần Gom giao dịch (Aggregation), Danh sách chặn (Deny List) và Truy thu nợ (Debt Recovery).

### Bước 2: Hiểu Chi Tiết Luồng Xử Lý (Runtime Sequence & Flows)
- **Các chương trong PDF:** Chương 6 đến Chương 16 (Trang 22 đến Trang 186).
- **Mục tiêu đạt được:**
  - Nắm được hành trình dữ liệu đi qua các module xử lý.
  - Biết cách ứng xử khi giao dịch bị nghẽn mạng hoặc vượt quá thời gian phản hồi (Timeout).
  - Hiểu cách xử lý khi hành khách qua cổng (Tap-in) thành công nhưng cuối ngày không trừ được tiền (Debt Generation).
  - Biết cơ chế hoạt động offline của Thiết bị đầu cuối (Terminal / Validator) khi mất kết nối mạng.

### Bước 3: Chuẩn Bị Triển Khai Code & Thiết Kế (Implementation & Architecture)
- **Các chương trong PDF:** Chương 17 (Trang 187-194) và các mô hình kỹ thuật bổ sung.
- **Mục tiêu đạt được:**
  - Chia nhỏ các miền nghiệp vụ (Bounded Contexts) và dịch vụ (Services).
  - Thiết kế Cơ sở dữ liệu (Database Schema), Máy trạng thái (State Machine), API và Sự kiện (Events).
  - Xây dựng Kế hoạch kiểm thử (Test Plan) và tách biệt Môi trường Dữ liệu Chủ thẻ (Cardholder Data Environment - CDE) đạt chuẩn PCI DSS.

---

# PHẦN I - NỀN TẢNG THANH TOÁN THẺ CHO NGƯỜI MỚI (PAYMENT FUNDAMENTALS)

## 1. Bài Toán Nghiệp Vụ Cần Giải Quyết *(Nguồn PDF: Trang 6-10)*

Khi một Đơn vị Chấp nhận Thanh toán (Merchant) hoặc Đơn vị Vận tải (Transit Operator) triển khai nhiều kênh thu tiền (Website, Ứng dụng di động - Mobile App, Máy chấp nhận thẻ - POS, Máy soát vé xe buýt - Validator, Cổng xoay Metro - Metro Gate, Mã QR, Ví điện tử - E-wallet), việc tích hợp riêng lẻ từng kênh với từng Ngân hàng hay Cổng thanh toán (Payment Gateway) sẽ gây ra các vấn đề nghiêm trọng:

1. **Phân mảnh giao tiếp:** Mỗi Cổng thanh toán sử dụng một chuẩn API, Mã xác thực (Credentials) và Mã phản hồi (Response Code) khác nhau. *(Nguồn PDF: Trang 8, 9)*
2. **Phức tạp quản lý:** Một đơn vị có thể có nhiều Mã đơn vị thanh toán (Merchant ID - MID) tại nhiều Ngân hàng thanh toán (Acquirer) khác nhau. *(Nguồn PDF: Trang 15, 16)*
3. **Thiếu linh hoạt:** Khó chọn được luồng chuyển tiếp giao dịch (Routing) tối ưu theo chi phí, tỷ lệ thành công hay Tổ chức thẻ (Card Scheme). *(Nguồn PDF: Trang 26, 29)*
4. **Không nhất quán:** Rủi ro quản lý rủi ro (Risk management), Thẻ đại diện (Token), Lịch sử giao dịch (Transaction history) và Đối soát tài chính (Reconciliation & Settlement) bị phân tán. *(Nguồn PDF: Trang 20, 23)*
5. **Đặc thù giao thông:** Mảng giao thông phát sinh thêm các nghiệp vụ đặc thù: Quẹt vào (Tap-in), Quẹt ra (Tap-out), Tính giá vé (Fare calculation), Gom giao dịch (Aggregation), Danh sách chặn (Deny list) và Truy thu nợ (Debt recovery). *(Nguồn PDF: Trang 40-51)*

**Giải pháp:** Hệ thống MPMS đóng vai trò làm **Bộ điều phối thanh toán trung tâm (Payment Orchestration) + Quản lý Merchant + Vận hành thanh toán giao thông (Transit Operations)**. *(Nguồn PDF: Trang 10, 12)*

```mermaid
flowchart LR
    CUSTOMER[Chủ thẻ / Hành khách<br/>Cardholder / Passenger]
    CHANNEL[Kênh thu tiền<br/>Web / App / POS / Validator / Metro Gate]
    MPMS[Hệ thống MPMS<br/>Merchant Payment Management System]
    PSP[Đối tác xử lý<br/>MPGS / NAPAS / Acquirer / Wallet]
    SCHEME[Tổ chức Thẻ<br/>Mastercard / Visa / JCB / Napas]
    ISSUER[Ngân hàng Phát hành<br/>Issuer Bank]

    CUSTOMER --> CHANNEL
    CHANNEL --> MPMS
    MPMS --> PSP
    PSP --> SCHEME
    SCHEME --> ISSUER
    ISSUER --> SCHEME --> PSP --> MPMS --> CHANNEL
```

> **Tóm tắt cốt lõi (Trang 10 PDF):** Kênh thu tiền (Channel) nắm thông tin đơn hàng/chuyến đi; MPMS nắm quy tắc kiểm tra, định tuyến và ghi nhận; Cổng thanh toán (Gateway/Acquirer/Scheme) đảm nhiệm gửi yêu cầu xử lý tài chính tới Ngân hàng phát hành (Issuer).

---

## 2. Mô Hình Thanh Toán Thẻ 4 Bên (4-Party Card Scheme Model) *(Nguồn PDF: Trang 2-5)*

Tài liệu chuẩn hóa mô hình thanh toán thẻ 4 bên theo chuẩn quốc tế:

| Thành phần | Tên tiếng Anh | Vai trò & Trách nhiệm kỹ thuật *(Nguồn PDF: Trang 2-3)* |
|---|---|---|
| **Chủ thẻ** | Cardholder / Passenger | Người sở hữu thẻ/phương tiện thanh toán, thực hiện quẹt thẻ (Tap), nhập OTP/3DS, nhận dịch vụ. |
| **Đơn vị chấp nhận** | Merchant / Transit Operator | Đơn vị bán hàng/vận chuyển. Tạo đơn hàng, tính giá vé, cung cấp dịch vụ chuyến đi. |
| **Ngân hàng thanh toán** | Acquirer / Acquiring Bank | Ngân hàng/Tổ chức ký hợp đồng chấp nhận thanh toán, cấp mã MID/TID, nhận dữ liệu giao dịch và chuyển tiền cho Merchant. |
| **Ngân hàng phát hành** | Issuer / Issuing Bank | Ngân hàng mở tài khoản/phát hành thẻ cho Chủ thẻ. Kiểm tra hạn mức, số dư, rủi ro gian lận (Fraud) và ra quyết định Chấp nhận (Approve) hoặc Từ chối (Decline). |
| **Tổ chức thẻ** | Card Scheme / Network | Mạng lưới kết nối (Mastercard, Visa, JCB, NAPAS). Định tuyến giao dịch, ban hành quy chuẩn (Mandate), bù trừ và quyết toán liên ngân hàng. |

```mermaid
flowchart LR
    M[Merchant / Nhà xe] -->|Yêu cầu cấp phép| A[Acquirer / Ngân hàng thanh toán]
    A -->|Chuyển tiếp Yêu cầu| N[Card Scheme / Tổ chức Thẻ]
    N -->|Định tuyến đúng| I[Issuer / Ngân hàng phát hành]
    I -->|Đồng ý / Từ chối| N
    N --> A
    A --> M

    C[Cardholder / Hành khách] -->|Sử dụng thẻ| M
    I -->|Cấp thẻ & Hạn mức| C
```

### 2.1. Phân Biệt Các Giai Đoạn Thanh Toán *(Nguồn PDF: Trang 4-5)*

Một giao dịch trải qua 5 giai đoạn độc lập:

1. **Ủy quyền / Giữ tiền (Authorization):** Ngân hàng phát hành (Issuer) kiểm tra thẻ và giữ (lock) số tiền tương ứng.
2. **Thu tiền thực tế (Capture):** Merchant xác nhận số tiền cuối cùng cần thu. Trong bán lẻ, bước Authorization và Capture thường được gộp làm một gọi là `PAY`.
3. **Gạch nợ / Bù trừ dữ liệu (Clearing):** Trao đổi file/dữ liệu giao dịch chi tiết giữa Ngân hàng thanh toán (Acquirer) và Ngân hàng phát hành (Issuer) để chốt nghĩa vụ tài chính.
4. **Quyết toán / Chuyển tiền ròng (Settlement):** Dòng tiền thực sự được chuyển giữa các ngân hàng thông qua Tổ chức thẻ.
5. **Đối chiếu (Reconciliation):** Merchant so khớp dữ liệu của mình với báo cáo từ Ngân hàng/Gateway để phát hiện chênh lệch, sót đơn hoặc sai phí.

```mermaid
sequenceDiagram
    autonumber
    participant C as Chủ thẻ (Cardholder)
    participant M as Merchant / MPMS
    participant A as Acquirer / Gateway
    participant S as Card Scheme
    participant I as Issuer Bank

    C->>M: Quẹt thẻ / Mua vé (Tap / Purchase)
    M->>A: Yêu cầu ủy quyền (Authorization Request)
    A->>S: Định tuyến (Route Authorization)
    S->>I: Chuyển yêu cầu (Authorization Request)
    I-->>S: Trả kết quả duyệt (Approve / Decline)
    S-->>A: Phản hồi ủy quyền
    A-->>M: Kết quả giữ tiền thành công (Authorized)

    Note over M,A: Sau khi xác định chính xác tổng tiền chuyến đi
    M->>A: Xác nhận thu tiền (Capture / Pay)
    A-->>M: Ghi nhận yêu cầu thu tiền (Capture Accepted)

    Note over A,I: Quá trình đối soát & gạch nợ cuối ngày (Clearing Batch - Trang 5 PDF)
    A->>S: Gửi file gạch nợ (Clearing Records)
    S->>I: Chuyển dữ liệu gạch nợ (Clearing Records)

    Note over A,I: Quá trình chuyển tiền ròng (Net Settlement - Trang 5 PDF)
    I-->>S: Chuyển tiền gạch nợ (Settlement Obligation)
    S-->>A: Chuyển tiền cho Acquirer
    A-->>M: Giải ngân về tài khoản Merchant
```

---

## 3. Bảng Thuật Ngữ Cần Thuộc Lòng *(Nguồn PDF: Trang 1-195)*

| Thuật ngữ | Viết tắt | Diễn giải chi tiết | Vị trí PDF |
|---|---|---|---|
| **Merchant Payment Management System** | MPMS | Hệ thống trung tâm quản lý Merchant, điều phối giao dịch và vận hành thanh toán. | Trang 1, 10, 12 |
| **Mastercard Payment Gateway Services** | MPGS | Cổng thanh toán quốc tế thuộc Mastercard. | Trang 8, 34-39 |
| **Automated Fare Collection** | AFC | Hệ thống thu vé tự động trong giao thông công cộng. | Trang 40-45 |
| **Merchant ID** | MID | Mã định danh đơn vị chấp nhận thanh toán do Acquirer/Gateway cấp. | Trang 15, 16 |
| **Terminal ID** | TID | Mã định danh thiết bị đầu cuối (POS, Validator, Cổng xoay). | Trang 15, 16 |
| **Merchant Category Code** | MCC | Mã nhóm ngành nghề kinh doanh (Ví dụ: 4111 cho vận tải hành khách). | Trang 16, 29 |
| **Primary Account Number** | PAN / FPAN | Số thẻ gốc (16 số trên mặt thẻ). Đây là dữ liệu cực kỳ nhạy cảm thuộc phạm vi PCI DSS. | Trang 31, 191 |
| **Masked PAN** | Masked PAN | Số thẻ đã được che bớt số (Ví dụ: `520000******1234`). | Trang 31, 191 |
| **Payment Account Reference** | PAR | Mã định danh duy nhất của tài khoản thanh toán, giúp liên kết số thẻ thật với token. | Trang 31, 188 |
| **Tokenization** | Token | Cơ chế thay thế số thẻ thật (PAN) bằng một chuỗi mã hóa an toàn để giao dịch. | Trang 31 |
| **3-D Secure** | 3DS | Chuẩn xác thực chủ thẻ cho giao dịch trực tuyến (OTP, Biometric, App Push). | Trang 37-38 |
| **Combined Dynamic Data Authentication** | CDA | Cơ chế xác thực mã bảo mật động trực tiếp trên chip thẻ EMV Contactless khi offline. | Trang 73, 106, 134 |
| **Pay As You Go** | PAYG | Mô hình gom nhiều chuyến đi trong ngày rồi thu một tổng tiền (Mastercard). | Trang 57-58, 134-142 |
| **Mobility & Transport Transaction** | MTT | Mô hình xử lý giao dịch di chuyển và giao thông của Visa. | Trang 57, 59, 161-170 |
| **Known Fare Transaction** | KFT | Mô hình giao dịch khi đã biết chính xác giá vé tại thời điểm quẹt (Visa). | Trang 54, 56, 101-110 |
| **Merchant Initiated Debt Recovery** | MIDR | Giao dịch thu hồi khoản nợ do Merchant chủ động phát động sau khi giao dịch trước bị từ chối. | Trang 62-65, 84, 118 |
| **First Ride Risk** | FRR | Cơ chế chấp nhận rủi ro chuyến đi đầu tiên của Mastercard. | Trang 65, 90, 149 |
| **Shared Liability Limit** | SLL | Hạn mức chia sẻ rủi ro tổn thất giao dịch giao thông của Visa. | Trang 65, 123, 177 |
| **Deny List** | Deny List | Danh sách chặn các thẻ/tài khoản đang nợ tiền hoặc có dấu hiệu gian lận. | Trang 48, 63, 188-189 |

---

# PHẦN II - KIẾN TRÚC HỆ THỐNG MPMS (SYSTEM ARCHITECTURE)

## 4. MPMS Là Gì và Không Phải Là Gì? *(Nguồn PDF: Trang 10-13, 28)*

### 4.1. MPMS ĐẢM NHẬN: *(Nguồn PDF: Trang 10, 12)*
- Lớp tiếp nhận yêu cầu thanh toán đa kênh (Multi-channel Payment Integration).
- Bộ điều phối định tuyến (Routing Engine) chọn MID và Gateway tối ưu.
- Điểm kiểm soát rủi ro (Risk Engine) trước khi đẩy giao dịch ra ngoài.
- Nơi quản lý cấu hình Merchant, Đơn vị dịch vụ (Service Provider) và Thiết bị (Terminal).
- Trung tâm lưu vết lịch sử giao dịch, đối soát tài chính (Reconciliation) và Báo cáo (Reporting).
- Trong mảng giao thông (Transit): Thêm tính năng Quản lý vé (Fare), Hành trình (Journey), Gom giao dịch (Aggregation), Danh sách chặn (Deny List) và Truy thu nợ (Debt Recovery).

### 4.2. MPMS KHÔNG PHẢI LÀ:
- Ngân hàng phát hành (Issuer).
- Tổ chức thẻ (Card Scheme).
- Ngân hàng thanh toán (Acquirer).
- Ví điện tử hoặc Hệ thống lưu ký giữ tiền (Escrow).
- Core Banking hay Hệ thống quyết toán bù trừ liên ngân hàng.

---

## 5. Kiến Trúc Tổng Thể & Bounded Contexts *(Nguồn PDF: Trang 11-13, 28, 45, 47)*

```mermaid
flowchart TB
    subgraph EDGE[Lớp tiếp nhận & Thiết bị - Trang 40 PDF]
        Passenger[Hành khách / Cardholder]
        Admin[Quản trị viên / Merchant Admin]
        Web[Website Bán Vé]
        App[Ứng dụng Mobile]
        Gate[Cổng xoay Metro / Gate]
        Val[Máy soát vé Bus / Validator]
    end

    subgraph MPMS[Hệ thống MPMS Central Hub - Trang 12 PDF]
        APIGW[Cổng kết nối API / Device Gateway]
        MM[Quản lý Merchant & Thiết bị<br/>Merchant & Device Management]
        FARE[Quản lý Giá vé & Hành trình<br/>Fare & Journey Engine]
        TX[Bộ điều phối Giao dịch<br/>Transaction Orchestrator]
        RISK[Động cơ Rủi ro & Deny List<br/>Risk & Deny List Engine]
        PAY[Bộ kết nối Thanh toán<br/>Payment Connector Service]
        FIN[Xử lý Tài chính & Đối soát<br/>Financial & Reconciliation]
    end

    subgraph EXT[Hệ thống Bên ngoài - Trang 13 PDF]
        MPGS[Cổng MPGS]
        NAPAS[Cổng NAPAS]
        ACQ[Acquirer Host]
        ISSUER[Issuer Bank / Card Scheme]
    end

    Passenger --> Web & App & Gate & Val
    Admin --> MM
    Web & App & Gate & Val --> APIGW
    APIGW --> TX & FARE
    FARE --> TX
    TX --> RISK --> PAY
    MM --> TX
    PAY --> MPGS & NAPAS & ACQ
    ACQ --> ISSUER
    TX -.-> FIN
```

### Phân Tách Hai Luồng Dữ Liệu Quan Trọng *(Nguồn PDF: Trang 28)*:
1. **Luồng Thời Gian Thực (Latency-Critical Flow):** `Terminal -> API Gateway -> Transaction Orchestrator -> Risk Engine -> Payment Connector -> Card Scheme`. Luồng này quyết định mở cổng xoay Metro trong dưới **300ms**. Tuyệt đối không gọi các tác vụ nặng như Báo cáo hay Ghi sổ kế toán đồng bộ (Synchronous) trên luồng này.
2. **Luồng Hậu Xử Xử Lý (Asynchronous Post-Processing Flow):** `Payment Event -> Message Broker -> History Ledger -> Financial Engine -> Reconciliation -> Reporting`. Luồng này xử lý bất đồng bộ thông qua Event Bus (RabbitMQ/Kafka).

---

## 6. Mô Hình Phân Lớp Thu Vé Tự Động (AFC 5-Layer Model) *(Nguồn PDF: Trang 40-45)*

Hệ thống thanh toán giao thông quốc tế được chia làm 5 lớp tiêu chuẩn (AFC 5-Layer Model):

| Lớp (Layer) | Tên gọi | Chức năng nghiệp vụ *(Nguồn PDF: Trang 41-44)* | Thành phần tương ứng trong MPMS |
|---|---|---|---|
| **Layer 1** | Phương tiện thanh toán (Fare Media) | Thẻ EMV Contactless, QR Code, Ví điện tử, Thẻ giao thông nội bộ. | Dữ liệu định danh thẻ (Token / PAR / Card Reference). |
| **Layer 2** | Thiết bị đầu cuối (Front-end Equipment) | Máy đọc thẻ Validator, Cổng xoay Metro, Máy bán vé tự động (AVM). | Ứng dụng thiết bị (Terminal App), SDK quét thẻ. |
| **Layer 3** | Trạm gom dữ liệu (Concentrator / Station System) | Quản lý tập trung các thiết bị tại từng ga/nhà xe, thu thập dữ liệu giao dịch local. | Quản lý thiết bị trạm (Device Management / MDM). |
| **Layer 4** | Trung tâm điều hành vé (Transit Back Office) | Tính giá vé, quản lý hành trình, gom giao dịch, xử lý thanh toán, quản lý nợ. | Subsystems: Fare Engine, Transaction Engine, Risk Engine. |
| **Layer 5** | Trung tâm quyết toán chung (Central Clearing House) | Bù trừ thu nhập giữa nhiều nhà xe/tuyến metro, phân chia doanh thu. | Financial Processing, Reconciliation & Revenue Allocation. |

---

# PHẦN III - QUY TRÌNH XỬ LÝ GIAO DỊCH THỜI GIAN THỰC (RUNTIME PIPELINE)

## 7. Quy Trình Tiếp Nhận & Định Tuyến Giao Dịch *(Nguồn PDF: Trang 25-33)*

```mermaid
sequenceDiagram
    autonumber
    participant T as Thiết bị (Validator / Gate)
    participant GW as Cổng API (API Gateway)
    participant TX as Điều phối Giao dịch (Transaction Orchestrator)
    participant RISK as Engine Rủi ro (Risk Engine)
    participant PAY as Kết nối Thanh toán (Payment Connector)
    participant PSP as Cổng Gateway (MPGS / NAPAS)

    T->>GW: Gửi Yêu cầu Thanh toán / Tap (kèm Idempotency Key)
    GW->>GW: Xác minh Chữ ký (mTLS / Signature) & Rate Limit
    GW->>TX: Chuyển đổi Yêu cầu Chuẩn hóa (Canonical Request)
    TX->>TX: Khởi tạo Trạng thái Giao dịch (RECEIVED)
    TX->>RISK: Kiểm tra Quy tắc Rủi ro (Evaluate Risk Rules - Trang 30 PDF)

    alt Bị Từ chối bởi Risk Engine
        RISK-->>TX: Kết quả Từ chối (REJECT) + Lý do
        TX-->>GW: Trả lỗi Rủi ro
        GW-->>T: Từ chối mở cổng / Báo lỗi
    else Được phép đi tiếp (ALLOWED)
        RISK-->>TX: Cho phép (ALLOW) + Ràng buộc Định tuyến (Trang 29 PDF)
        TX->>PAY: Gửi lệnh Ủy quyền (Authorize Command)
        PAY->>PSP: Gọi API cổng MPGS / NAPAS theo định dạng riêng (Trang 31 PDF)
        PSP-->>PAY: Phản hồi từ Cổng / Ngân hàng
        PAY-->>TX: Chuẩn hóa Mã kết quả (Normalized Result)
        TX->>TX: Cập nhật Trạng thái (AUTHORIZED / DECLINED)
        TX-->>GW: Trả kết quả chuẩn hóa
        GW-->>T: Phản hồi Thiết bị (Mở cổng / Từ chối)
    end
```

---

## 8. Xử Lý Nghẽn Mạng & Trạng Thái Bất Định (Handling UNKNOWN State) *(Nguồn PDF: Trang 28, 31)*

Trong giao dịch thanh toán thẻ, sự cố rủi ro nhất là **Kết nối quá thời gian chờ (Timeout)** khi MPMS gọi sang Cổng thanh toán (MPGS/NAPAS). Khi đó, MPMS chưa nhận được phản hồi nên không thể biết tiền đã bị trừ hay chưa.

```mermaid
stateDiagram-v2
    direction TB

    state "GỬI YÊU CẦU<br/>(SENT)" as SENT
    state "THÀNH CÔNG<br/>(APPROVED)" as APPROVED
    state "TỪ CHỐI<br/>(DECLINED)" as DECLINED
    state "BẤT ĐỊNH<br/>(UNKNOWN)" as UNKNOWN
    state "CHỜ HỦY<br/>(REVERSAL_PENDING)" as REVERSAL_PENDING
    state "ĐÃ HỦY<br/>(REVERSED)" as REVERSED
    state "ĐÃ THU TIỀN<br/>(CAPTURED)" as CAPTURED

    [*] --> SENT: Gửi yêu cầu (MPGS/NAPAS)

    SENT --> APPROVED: Nhận phản hồi Approve
    SENT --> DECLINED: Nhận phản hồi Decline
    SENT --> UNKNOWN: Mất kết nối / Timeout

    UNKNOWN --> APPROVED: Inquiry -> Xác nhận đã trừ tiền
    UNKNOWN --> DECLINED: Inquiry -> Xác nhận chưa tạo GD
    UNKNOWN --> REVERSAL_PENDING: Hết thời gian nghiệp vụ / Timeout

    REVERSAL_PENDING --> REVERSED: Thực hiện Hủy giữ tiền thành công (Reversal)

    APPROVED --> CAPTURED: Quyết toán / Thu tiền (Capture)
    APPROVED --> REVERSED: Hủy giao dịch (Refund / Void)
```

---

# PHẦN IV - NGHIỆP VỤ THANH TOÁN GIAO THÔNG (OPEN-LOOP TRANSIT PAYMENTS)

## 9. Phân Biệt Các Mô Hình Thanh Toán Transit *(Nguồn PDF: Trang 52-61)*

```mermaid
flowchart TD
    MODEL["Mô hình Thanh toán Transit - Trang 52 PDF"]
    MODEL --> RETAIL["Bán lẻ Thông thường<br/>Retail-Like Acceptance - Trang 54, 55 PDF"]
    MODEL --> KNOWN["Biết trước Giá vé<br/>Known Fare Transaction - KFT - Trang 54, 56 PDF"]
    MODEL --> AGG["Gom Giao dịch<br/>Pay As You Go / MTT - Trang 57-61 PDF"]

    RETAIL --> RETAIL_DESC["Xử lý real-time như mua hàng tại tiệm. Phù hợp xe buýt vé đồng giá."]
    KNOWN --> KNOWN_DESC["Mô hình Visa KFT. Xác định số tiền ngay khi quẹt, ủy quyền tức thì hoặc trì hoãn."]
    AGG --> AGG_DESC["Mô hình Mastercard PAYG & Visa MTT. Giữ tiền tạm tính (Nominal), tính tổng vé khi quẹt ra, gom nhiều chuyến rồi mới thu tiền thật (Capture)."]
```

---

## 10. Luồng Gom Giao Dịch Metro (Mastercard PAYG & Visa MTT Flow) *(Nguồn PDF: Trang 60, 134-142, 161-170)*

```mermaid
sequenceDiagram
    autonumber
    participant P as Hành khách (Passenger)
    participant IN as Cổng Vào (Entry Gate)
    participant OUT as Cổng Ra (Exit Gate)
    participant FARE as Động cơ Giá vé (Fare Engine)
    participant TX as Động cơ Giao dịch (Transaction Engine)
    participant PSP as Cổng Thanh toán (MPGS)

    P->>IN: Quẹt vào (Tap-in)
    IN->>IN: Kiểm tra Hạn thẻ local, Deny List local & Chip CDA (Trang 134 PDF)
    IN->>FARE: Gửi sự kiện TAP_IN
    FARE->>FARE: Khởi tạo Chuyến đi (Journey) & Chu kỳ Gom (Aggregation Cycle)

    opt Nếu là lượt quẹt đầu tiên trong chu kỳ
        FARE->>TX: Yêu cầu Giữ tiền Danh nghĩa (Nominal Auth - Trang 135 PDF)
        TX->>PSP: Gửi AUTHORIZE 1.000 VND / 10.000 VND
        PSP-->>TX: Phản hồi Thành công (Approved)
    end

    FARE-->>IN: Trả lệnh Mở cổng xoay (Open Gate)

    Note over P: Hành khách di chuyển trên tàu Metro

    P->>OUT: Quẹt ra (Tap-out)
    OUT->>FARE: Gửi sự kiện TAP_OUT
    FARE->>FARE: So khớp Chuyến đi (Match Journey) & Tính giá vé chính xác (Trang 136 PDF)
    FARE->>FARE: Cộng dồn tiền vé vào Chu kỳ Gom (Aggregation)

    alt Chu kỳ Gom vẫn chưa kết thúc
        FARE-->>OUT: Đóng chuyến đi, mở cổng cho ra, chờ chuyến tiếp theo
    else Chu kỳ Gom kết thúc (Hết ngày / Đạt hạn mức tiền / Đạt số chuyến)
        FARE->>TX: Lệnh thu tổng tiền gom (Capture Aggregated Fare - Trang 138 PDF)
        TX->>PSP: Gọi API CAPTURE (Ví dụ: Tổng 45.000 VND)
        PSP-->>TX: Kết quả Thu tiền thành công
    end
```

---

## 11. Quy Trình Quản Lý Danh Sách Chặn (Deny List Management) *(Nguồn PDF: Trang 48, 63, 188-189)*

Khi một giao dịch thu tiền cuối ngày hoặc giao dịch gom bị Ngân hàng từ chối (Declined do thẻ hết tiền, thẻ bị khóa...), thẻ đó bắt buộc phải bị đưa vào **Danh sách chặn (Deny List)** để ngăn hành khách tiếp tục đi xe tự do.

```mermaid
flowchart TD
    A["Giao dịch Thu tiền bị Ngân hàng Từ chối"] --> B{"Lỗi do Kỹ thuật hay do Thẻ?"}
    B -->|Lỗi Kỹ thuật / Timeout| C["KHÔNG đưa vào Deny List<br/>Tiến hành thử lại ngầm"]
    B -->|Thẻ hết tiền / Khóa thẻ| D["Tạo Hồ sơ Nợ - Debt Record"]
    D --> E["Thêm Mã định danh Thẻ vào Deny List - Trang 188 PDF"]
    E --> F["Đóng gói Phiên bản Danh sách Chặn mới - Version Sync"]
    F --> G["Đẩy xuống các Thiết bị Terminal / Gate trong tối đa 60 phút - Trang 188 PDF"]
    G --> H["Lần quẹt tiếp theo của Thẻ tại Cổng sẽ bị TỪ CHỐI"]

    I["Hành khách Nạp tiền & Nộp Nợ thành công"] --> J["Xóa Thẻ khỏi Deny List"]
    J --> K["Phát hành Version Deny List mới"]
    K --> L["Đồng bộ xuống Terminal -> Thẻ được Đi lại bình thường"]
```

---

## 12. Vòng Đời Truy Thu Nợ (Debt Recovery Lifecycle) *(Nguồn PDF: Trang 62-65, 84-89, 118-122, 143-148, 171-176)*

```mermaid
stateDiagram-v2
    direction TB

    state "KHỞI_TẠO\n(CREATED)" as CREATED
    state "LÊN_LỊCH\n(SCHEDULED)" as SCHEDULED
    state "ĐANG_THỬ\n(ATTEMPTING)" as ATTEMPTING
    state "THU_HỒI_THÀNH_CÔNG\n(RECOVERED)" as RECOVERED
    state "THẤT_BẠI_CÓ_THỂ_THỬ_LẠI\n(TEMP_RECOVERABLE)" as TEMP_RECOVERABLE
    state "THẤT_BẠI_VĨNH_VIỄN\n(UNRECOVERABLE)" as UNRECOVERABLE
    state "ĐỦ_ĐIỀU_KIỆN_FRR_SLL\n(FRR_ELIGIBLE)" as FRR_ELIGIBLE
    state "CHỊU_TỔN_THẤT\n(MERCHANT_LIABILITY)" as MERCHANT_LIABILITY
    state "ĐÃ_GỬI_YÊU_CẦU_BỒI_HOÀN\n(CLAIMED)" as CLAIMED
    state "KẾT_THÚC\n(CLOSED)" as CLOSED

    [*] --> CREATED
    CREATED --> SCHEDULED: Đưa vào Hàng đợi Truy thu ngầm (Trang 64 PDF)
    SCHEDULED --> ATTEMPTING: Tiến hành gọi API thu tiền
    ATTEMPTING --> RECOVERED: Ngân hàng phê duyệt trừ tiền
    ATTEMPTING --> TEMP_RECOVERABLE: Lỗi số dư (Retry sau - Trang 189 PDF)
    ATTEMPTING --> UNRECOVERABLE: Thẻ bị hủy / Khóa vĩnh viễn

    TEMP_RECOVERABLE --> SCHEDULED: Hết thời gian giãn cách retry
    TEMP_RECOVERABLE --> UNRECOVERABLE: Đã thử quá số lần cho phép (Tối đa 3 lần/tuần - Trang 189 PDF)

    UNRECOVERABLE --> FRR_ELIGIBLE: Thỏa mãn quy tắc bồi hoàn (Trang 65, 90, 123 PDF)
    UNRECOVERABLE --> MERCHANT_LIABILITY: Merchant tự chịu rủi ro

    FRR_ELIGIBLE --> CLAIMED
    RECOVERED --> CLOSED: Xóa Deny List
    CLAIMED --> CLOSED
```

---

# PHẦN V - THIẾT KẾ KỸ THUẬT DÀNH CHO LẬP TRÌNH VIÊN (ENGINEERING SPECIFICATIONS)

## 13. Sơ Đồ Thực Thể Cơ Sở Dữ Liệu (Domain ERD Diagram) *(Nguồn PDF: Trang 14-24, 46-51, 187-194)*

```mermaid
erDiagram
    MERCHANT ||--o{ SERVICE : owns
    MERCHANT ||--o{ MID : has
    SERVICE ||--o{ TERMINAL : uses
    TERMINAL ||--o{ TAP_EVENT : produces
    PAYMENT_ACCOUNT ||--o{ TAP_EVENT : used_for
    TAP_EVENT }o--|| JOURNEY : belongs_to
    JOURNEY }o--|| AGGREGATION : aggregates_into
    AGGREGATION ||--o{ PAYMENT_ORDER : creates
    PAYMENT_ORDER ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT_ORDER ||--o| DEBT : may_create
    DEBT ||--o{ DEBT_RECOVERY_ATTEMPT : retried_by
    PAYMENT_ACCOUNT ||--o{ DENY_LIST_ENTRY : may_have

    MERCHANT {
      string merchant_id PK
      string merchant_name
    }
    MID {
      string mid PK
      string mcc
      string acquirer_code
    }
    TERMINAL {
      string tid PK
      string device_id
      string station_id
    }
    TAP_EVENT {
      string event_id PK
      string tid FK
      datetime tap_time
      string event_type
    }
    JOURNEY {
      string journey_id PK
      string account_ref
      string status
      decimal calculated_fare
    }
    AGGREGATION {
      string aggregation_id PK
      decimal total_amount
      string state
    }
    PAYMENT_ORDER {
      string order_id PK
      string idempotency_key
      decimal amount
      string status
    }
    PAYMENT_ATTEMPT {
      string attempt_id PK
      string order_id FK
      string provider_ref
      string response_code
    }
    DEBT {
      string debt_id PK
      decimal debt_amount
      string status
    }
    DENY_LIST_ENTRY {
      string entry_id PK
      string account_ref
      string status
    }
```

---

## 14. BẢNG MÃ TRA CỨU VỊ TRÍ 195 TRANG TRONG FILE PDF GỐC (APPENDIX - PDF INDEX)

Để giúp bạn tra cứu trực tiếp vào file `Merchant solutions.pdf`, dưới đây là bảng chỉ mục chi tiết từ Trang 1 đến Trang 195:

| Trang PDF | Nội dung chi tiết |
|---:|---|
| **Trang 1** | Trang bìa tài liệu Merchant Management System. |
| **Trang 2-5** | Mô hình thanh toán thẻ 4 bên và định nghĩa Authorization / Clearing / Settlement. |
| **Trang 6-9** | Tổng quan các luồng giao dịch POS bán lẻ, E-commerce qua MPGS / NAPAS. |
| **Trang 10** | Ba vai trò chính của hệ thống MPMS (Kỹ thuật, Nghiệp vụ, Vận hành). |
| **Trang 11-13** | Sơ đồ kiến trúc tổng thể 9 module chức năng của MPMS. |
| **Trang 14-18** | Khối Quản lý Merchant, Service Provider, Terminal, Account và Loyalty. |
| **Trang 19-21** | Khối Quản lý Giao dịch (Processing, Risk Engine, Payment Connectors). |
| **Trang 22-24** | Khối Quản lý Vận hành (Kế toán, Đối soát Reconciliation, Báo cáo). |
| **Trang 25-33** | Chi tiết các chức năng xử lý giao dịch, Bộ định tuyến (Routing), Mã hóa Token/KMS. |
| **Trang 34-39** | Tích hợp cổng MPGS E-commerce (Hosted Checkout, Hosted Session, Direct Payment, 3DS). |
| **Trang 40-45** | Mô hình 5 lớp của Hệ thống Thu vé Tự động AFC (Layer 1 đến Layer 5). |
| **Trang 46-51** | Mở rộng MPMS cho Giao thông (Fare Engine, Device Management, Terminal Apps, APIs). |
| **Trang 52-61** | Tổng quan các mô hình thanh toán Transit mở (Open-loop) của Mastercard và Visa. |
| **Trang 62-65** | Quản lý Nợ (Debt Recovery), Bồi hoàn rủi ro chuyến đầu (FRR) và Chia sẻ rủi ro (SLL). |
| **Trang 66-98** | Các luồng giao dịch chi tiết Mastercard Xe buýt (Retail-like, Deferred, PAYG, MIDR, FRR, Zero debt). |
| **Trang 99-131** | Các luồng giao dịch chi tiết Visa Xe buýt (KFT real-time, KFT deferred, MTT Bus, MIDR, SLL, Zero debt). |
| **Trang 132-158** | Các luồng giao dịch chi tiết Mastercard Metro (PAYG Metro tap-in/tap-out, MIDR, FRR, Zero debt Metro). |
| **Trang 159-186** | Các luồng giao dịch chi tiết Visa Metro (MTT Metro, VERIFY, MIDR, SLL/FRR, Zero debt Metro). |
| **Trang 187-194** | Kế hoạch triển khai Metro, Backlog công việc và Quy trình chứng nhận thiết bị (Certification). |
| **Trang 195** | Sinh trắc học trong Giao thông (Biometric placeholder). |

---
