# MERCHANT SOLUTIONS - BẢN DÀNH CHO KỸ SƯ LẬP TRÌNH
## MPMS, MPGS, AFC và thanh toán open-loop cho Bus/Metro

> **Nguồn diễn giải:** `Merchant solutions.pdf` - 195 trang.  
> **Đối tượng đọc:** lập trình viên mới, backend/frontend/mobile engineer, solution architect, QA, DevOps và kỹ sư tích hợp thanh toán.  
> **Mục tiêu:** đọc xong có thể hiểu hệ thống làm gì, dữ liệu đi qua đâu, các module phối hợp thế nào, và cần code/test những gì.

---

## Quy ước của tài liệu này

Tài liệu gốc là một **solution concept + functional blueprint + card-scheme flow handbook**, chưa phải BRD/SRS hoặc API specification hoàn chỉnh. Vì vậy nội dung dưới đây dùng ba nhãn:

- **[Theo PDF]**: nội dung có trực tiếp trong tài liệu khách hàng.
- **[Diễn giải]**: viết lại bằng ngôn ngữ kỹ thuật dễ hiểu nhưng không thay đổi ý nghĩa.
- **[Đề xuất kỹ thuật]**: bổ sung để đội phát triển có thể biến concept thành hệ thống chạy được; cần khách hàng/acquirer/card scheme phê duyệt trước khi triển khai production.

> Các JSON, API path, database schema và state trong tài liệu này là **mẫu thiết kế**, không phải contract chính thức của MPGS/NAPAS. Khi tích hợp phải dùng đúng API version, scheme mandate và tài liệu do acquirer cung cấp.

---

# 0. Cách học nhanh

## 0.1. Lộ trình 3 vòng

### Vòng 1 - Hiểu bức tranh lớn

Đọc các chương 1, 2, 3, 5 và 12. Sau vòng này bạn phải trả lời được:

- Ai là Merchant, Acquirer, Issuer, Cardholder?
- MPMS đứng ở đâu?
- Tap-in/tap-out khác thanh toán bán lẻ thế nào?
- Vì sao cần aggregation, deny list và debt recovery?

### Vòng 2 - Hiểu luồng chạy thật

Đọc các chương 6 đến 18. Sau vòng này bạn phải mô tả được:

- Request đi qua module nào trước/sau?
- Khi authorization timeout thì làm gì?
- Khi tap-in thành công nhưng cuối ngày không thu được tiền thì state nào được tạo?
- Terminal mất mạng vẫn mở cổng theo rule nào?

### Vòng 3 - Chuẩn bị code

Đọc các chương 19 đến 31. Sau vòng này bạn có thể:

- Chia bounded context/module;
- Thiết kế entity, state machine, API và event;
- Lập test plan;
- Tách PCI Cardholder Data Environment khỏi phần còn lại;
- Ước lượng backlog MVP.

## 0.2. Cách đọc sơ đồ Mermaid

- Mũi tên `A --> B`: A gọi hoặc đẩy dữ liệu sang B.
- Mũi tên hai chiều `<-->`: hai hệ thống trao đổi request/response hoặc đồng bộ hai chiều.
- `sequenceDiagram`: đọc từ trên xuống theo thời gian.
- `stateDiagram-v2`: đọc như vòng đời của một object.
- `flowchart`: đọc như luồng quyết định hoặc kiến trúc.

---

# PHẦN I - NỀN TẢNG PAYMENT CHO NGƯỜI MỚI

# 1. Hệ thống này giải quyết bài toán gì?

**[Diễn giải]** Một merchant hoặc transit operator có nhiều kênh nhận thanh toán: website, app, POS, validator tại xe buýt, gate tại metro, QR và ví điện tử. Nếu mỗi kênh tự tích hợp trực tiếp với từng ngân hàng/gateway, hệ thống sẽ nhanh chóng trở nên khó quản lý:

- Mỗi gateway có API, credential và response code khác nhau;
- Một merchant có thể có nhiều MID và nhiều acquirer;
- Cần chọn route theo phí, khả dụng và card scheme;
- Cần thống nhất risk rule, token, lịch sử, đối soát và settlement;
- Transit có thêm tap-in, tap-out, fare calculation, aggregation, deny list và debt recovery.

MPMS được đặt ở giữa để làm **payment orchestration + merchant management + transit payment operations**.

```mermaid
flowchart LR
    CUSTOMER[Cardholder / Passenger]
    CHANNEL[Web / App / POS / Validator / Metro Gate]
    MPMS[MPMS / Payment Hub]
    PSP[MPGS / NAPAS / Acquirer / Wallet]
    SCHEME[Mastercard / Visa / JCB / Domestic Network]
    ISSUER[Issuer Bank]

    CUSTOMER --> CHANNEL
    CHANNEL --> MPMS
    MPMS --> PSP
    PSP --> SCHEME
    SCHEME --> ISSUER
    ISSUER --> SCHEME --> PSP --> MPMS --> CHANNEL
```

Nói ngắn gọn:

> **Channel biết khách đang mua hoặc đang đi chuyến nào; MPMS biết phải kiểm tra, định tuyến và ghi nhận giao dịch thế nào; gateway/acquirer/card scheme biết cách gửi giao dịch tới issuer và xử lý tài chính.**

---

# 2. Mô hình thanh toán thẻ 4 bên

**Nguồn PDF:** trang 2-5.

| Thành phần | Vai trò | Ví dụ trách nhiệm kỹ thuật |
|---|---|---|
| Cardholder | Chủ thẻ/người trả tiền | Tap thẻ, nhập OTP 3DS, nhận kết quả |
| Merchant | Đơn vị bán hàng/dịch vụ | Tạo order, tính giá, phục vụ hàng hóa/chuyến đi |
| Acquirer | Ngân hàng/tổ chức chấp nhận thanh toán | Cấp MID/TID, nhận transaction, thanh toán cho merchant |
| Issuer | Ngân hàng phát hành thẻ | Kiểm tra thẻ, hạn mức, fraud và approve/decline |
| Card Scheme/Network | Mạng kết nối acquirer và issuer | Routing, rule, clearing, settlement, mandate |

```mermaid
flowchart LR
    M[Merchant] -->|Gửi yêu cầu thanh toán| A[Acquirer]
    A -->|Authorization request| N[Card Scheme / Network]
    N -->|Chuyển tới đúng ngân hàng| I[Issuer]
    I -->|Approve / Decline| N
    N --> A
    A --> M

    C[Cardholder] -->|Dùng thẻ| M
    I -->|Phát hành thẻ/tài khoản| C
```

## 2.1. Phân biệt Authorization, Capture, Clearing, Settlement

Một lỗi phổ biến của người mới là xem `APPROVED` như tiền đã vào tài khoản merchant. Thực tế các giai đoạn khác nhau:

1. **Authorization**: issuer đồng ý giao dịch hoặc giữ hạn mức.
2. **Capture**: merchant xác nhận số tiền cuối cùng cần thu. Một số mô hình dùng `PAY` để authorize và capture cùng lúc.
3. **Clearing**: record tài chính được trao đổi và tính nghĩa vụ giữa các bên.
4. **Settlement**: tiền ròng thực sự được chuyển.
5. **Reconciliation**: merchant đối chiếu record của mình với gateway/acquirer để phát hiện thiếu, trùng, sai số tiền hoặc sai phí.

```mermaid
sequenceDiagram
    autonumber
    participant C as Cardholder
    participant M as Merchant/MPMS
    participant A as Acquirer/Gateway
    participant S as Card Scheme
    participant I as Issuer

    C->>M: Mua hàng / tap thẻ
    M->>A: Authorization request
    A->>S: Route authorization
    S->>I: Authorization request
    I-->>S: Approve/Decline
    S-->>A: Response
    A-->>M: Authorization response

    Note over M,A: Sau khi số tiền cuối cùng được xác định
    M->>A: Capture/Pay
    A-->>M: Capture accepted

    Note over A,I: Clearing batch/file/message
    A->>S: Clearing records
    S->>I: Clearing records

    Note over A,I: Settlement tiền ròng
    I-->>S: Settlement obligation
    S-->>A: Net settlement
    A-->>M: Merchant settlement
```

## 2.2. Ví dụ dễ hiểu

- Authorization giống việc ngân hàng nói: “Thẻ này hiện có khả năng trả và tôi chấp thuận giao dịch.”
- Capture giống việc merchant nói: “Số tiền cuối cùng cần thu là 32.000 VND.”
- Clearing/settlement giống quy trình hậu kiểm và chuyển tiền giữa các ngân hàng sau đó.

Trong Metro PAYG, số tiền tại tap-in có thể chỉ là **nominal amount**; giá vé cuối cùng chỉ biết sau tap-out hoặc sau khi kết thúc aggregation.

---

# 3. Các thuật ngữ phải thuộc trước khi code

| Thuật ngữ | Giải thích ngắn gọn |
|---|---|
| MPMS | Merchant Payment Management System - hệ thống trung tâm quản lý merchant, giao dịch và vận hành |
| MPGS | Mastercard Payment Gateway Services |
| AFC | Automated Fare Collection - thu vé tự động |
| MID | Merchant ID do acquirer/gateway cấp |
| TID | Terminal ID của POS/validator/gate |
| MCC | Merchant Category Code |
| PAN/FPAN | Số thẻ gốc, dữ liệu nhạy cảm thuộc PCI DSS |
| Masked PAN | Số thẻ đã che, ví dụ `520000******1234` |
| PAN Hash | Hash dùng để so khớp, không dùng để thanh toán |
| Token | Giá trị thay thế PAN cho xử lý an toàn hơn |
| PAR | Payment Account Reference, giúp liên kết các biểu diễn của cùng tài khoản thanh toán |
| 3DS | Xác thực cardholder trong e-commerce |
| ACS | Hệ thống của issuer thực hiện 3DS challenge/frictionless |
| EMV Contactless | Chuẩn thẻ chip không tiếp xúc |
| CDA | Combined Dynamic Data Authentication, kiểm tra tính hợp lệ của thẻ/cryptogram |
| Retail-Like | Giao dịch transit gần giống giao dịch bán lẻ |
| KFT | Visa Known Fare Transaction - biết giá vé ngay |
| PAYG | Mastercard Pay As You Go - gom nhiều chuyến rồi thu tổng |
| MTT | Visa Mobility & Transport Transaction |
| Aggregation | Gom nhiều tap/journey vào một chu kỳ thanh toán |
| Deny List | Danh sách payment account không được phép đi tiếp |
| MIDR | Merchant Initiated Debt Recovery |
| FRR | Mastercard First Ride Risk |
| SLL | Shared Liability Limit, cách tài liệu mô tả cơ chế liability của Visa |
| Reversal | Hủy/giải phóng authorization khi kết quả không hoàn tất hoặc không còn cần |
| Void | Hủy transaction trước khi hoàn tất clearing theo khả năng gateway |
| Idempotency | Gửi lại cùng request nhưng không tạo charge/trạng thái trùng |

---

# 4. MPMS là gì và không phải là gì?

## 4.1. MPMS là

- Một lớp nhận payment request từ nhiều channel;
- Một orchestration engine chọn MID/gateway;
- Một risk-control point trước khi gửi giao dịch;
- Một nơi quản lý merchant/service/terminal;
- Một hệ thống đồng bộ transaction history, reconciliation và reporting;
- Với transit: thêm fare, journey, aggregation, deny list, debt recovery và device management.

## 4.2. MPMS không mặc nhiên là

- Issuer;
- Card scheme;
- Acquirer;
- Hệ thống giữ tiền;
- Ví điện tử;
- Core banking;
- Hệ thống quyết toán liên ngân hàng.

**[Đề xuất kỹ thuật]** Trong MVP, nên giữ MPMS ở vai trò **technical payment orchestrator**: merchant ký trực tiếp với acquirer/PSP, sở hữu MID và nhận settlement trực tiếp. Điều này giảm đáng kể phạm vi pháp lý và vận hành dòng tiền.

---

# PHẦN II - KIẾN TRÚC MPMS

# 5. System Context - MPMS đứng ở đâu?

**Nguồn PDF:** trang 10-13, 28, 45, 47.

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

## 5.1. Hai luồng dữ liệu khác nhau

Người mới cần tách rõ:

### Luồng latency-critical

`Terminal -> Transaction Processing -> Risk -> Payment Connector -> Gateway`

Luồng này ảnh hưởng trực tiếp thời gian mở gate. Không nên gọi reporting, BI hoặc tác vụ kế toán đồng bộ trong đường đi chính.

### Luồng hậu xử lý

`Transaction Event -> History -> Financial -> Reconciliation -> Reporting`

Luồng này có thể xử lý bất đồng bộ bằng message broker/event stream.

---

# 6. Kiến trúc AFC 5 lớp và cách map vào phần mềm

**Nguồn PDF:** trang 40-45.

```mermaid
flowchart TB
    L1[Layer 1 - Fare Media<br/>Cash, EMV Card, QR, Device Pay, Transit Card, Wallet]
    L2[Layer 2 - Front-end Equipment<br/>Validator, Gate, Mobile, Service Desk, Inspector]
    L3[Layer 3 - Concentrator<br/>Terminal Management, Usage Data Collection]
    L4[Layer 4 - Transit Back Office<br/>Fare, Journey, Account, Payment Processing]
    L5[Layer 5 - Central Clearing House<br/>Reconciliation, Settlement, Reporting, Revenue Partition]

    L1 --> L2 --> L3 --> L4 --> L5
```

| AFC Layer | Ý nghĩa | Module gần tương ứng trong MPMS |
|---|---|---|
| Layer 1 | Phương tiện thanh toán | Card/token/QR/wallet reference |
| Layer 2 | Thiết bị tiếp xúc với hành khách | Terminal app, validator, metro gate |
| Layer 3 | Thu thập và quản lý thiết bị | MDM, Device Management, Usage Collection |
| Layer 4 | Nghiệp vụ transit | Fare, journey, transaction, risk, payment |
| Layer 5 | Hậu kiểm tài chính | Financial, history, reconciliation, reporting |

**Điểm quan trọng:** Layer 4 và 5 có thể nằm trong cùng một platform nhưng không nên trộn cùng database model và transaction boundary. Payment authorization cần nhanh; reconciliation có thể chạy batch.

---

# 7. Bản đồ module của MPMS

**Nguồn PDF:** trang 11-24 và 46-51.

```mermaid
flowchart LR
    subgraph MM[Merchant Management]
        MST[Merchant / Service / Terminal]
        IAM[Account & Access]
        LP[Loyalty & Promotion]
    end

    subgraph TM[Transaction Management]
        TP[Transaction Processing]
        RISK[Risk Management]
        PAY[Payment Processing]
    end

    subgraph OM[Operation Management]
        FIN[Financial Processing]
        HIST[Historical Transaction]
        REPORT[Reporting]
    end

    subgraph TRANSIT[Transit Extension]
        FARE[Fare & Journey]
        DEVICE[Device Management]
        LIST[Deny/Debt/FRR Lists]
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

## 7.1. Merchant/Service/Terminal Management

**Trách nhiệm**

- Merchant profile;
- Acquirer contract, pricing;
- MID, MCC, gateway;
- Service provider và Service ID;
- TID, terminal location;
- Integration model: Hosted Checkout, Hosted Session, Direct Payment;
- Routing profile;
- Transaction type: authorize, capture, pay, void, refund, verify, tokenize.

**Input:** cấu hình từ merchant/acquirer.  
**Output:** profile đã version hóa cho Transaction, Risk, Payment và Reporting.

**Không nên làm:** xử lý authorization runtime hoặc lưu raw card data.

## 7.2. Account Management

- Admin/operator user;
- Client user;
- Service provider user;
- RBAC theo module;
- MFA;
- KYC status và client authentication reference.

**[Đề xuất kỹ thuật]** Không tự xây authentication nếu doanh nghiệp đã có IdP. Dùng OIDC/OAuth2, còn MPMS quản lý role, permission, merchant scope và approval policy.

## 7.3. Loyalty & Promotion

- Earn/burn rate;
- Loyalty balance;
- Promotion period/rule/funding;
- Thứ tự áp dụng chương trình;
- Accounting cho point/promotion.

**Rủi ro thiết kế:** loyalty không được làm chậm đường thanh toán. Nên tính bất đồng bộ sau khi payment/journey đạt trạng thái phù hợp.

## 7.4. Transaction Processing

Đây là “nhạc trưởng”:

- Nhận request;
- Kiểm tra idempotency;
- Resolve merchant/service/MID;
- Chọn gateway;
- Gọi risk;
- Gọi payment connector;
- Quản lý state, timeout, retry/inquiry/reversal;
- Phát event cho history/finance.

## 7.5. Risk Management

- Positive/negative list;
- BIN/card/email/mobile/IP country rule;
- Count velocity;
- Amount velocity;
- Merchant threshold;
- Custom rule;
- Hành động: allow, warn/review, reject, force route, require authentication.

## 7.6. Payment Processing

- Adapter cho MPGS, NAPAS, acquirer và wallet;
- API/ISO 8583 mapping;
- Credential, certificate và key reference;
- Token/PAN vault interaction;
- Normalize response code;
- Status inquiry, reversal và connector health.

## 7.7. Historical Transaction

- Canonical transaction record;
- Request/response đã mask;
- Timeline thay đổi trạng thái;
- Approval/response code;
- Reconciliation và settlement status;
- Data source cho portal và support.

## 7.8. Financial Processing

- Accounting rule;
- Processing fee/commission;
- Invoice integration;
- Reconciliation;
- Settlement;
- Loyalty/promotion accounting;
- Mismatch workflow.

## 7.9. Reporting

- Volume theo MID/Service ID;
- Processing fee;
- Pending settlement;
- Reconciliation mismatch;
- Gateway/acquirer performance;
- Device và transit operation metrics.

## 7.10. Fare Management

- Station/route/trip/fare type;
- Tap-in/tap-out;
- Journey matching;
- Fare calculation;
- Aggregation;
- Ticket payment state;
- Deny/debt/FRR list;
- Passenger travel history.

## 7.11. Device Management

- Terminal inventory;
- App/firmware/profile version;
- Connection/heartbeat;
- Device health;
- EMV profile;
- List version;
- Remote deployment và rollback.

---

# 8. Logical Deployment Architecture

Phần này là **[Đề xuất kỹ thuật]** để biến module trong PDF thành hệ thống có thể triển khai.

```mermaid
flowchart TB
    subgraph DMZ[Edge / DMZ]
        WAF[WAF / DDoS Protection]
        APIGW[API Gateway]
        DEVGW[Device Gateway / mTLS]
    end

    subgraph APP[Application Zone]
        MerchantSvc[Merchant Config Service]
        FareSvc[Fare & Journey Service]
        TxSvc[Transaction Orchestrator]
        RiskSvc[Risk Engine]
        ConnectorSvc[Payment Connector Service]
        DebtSvc[Debt Recovery Service]
        DeviceSvc[Device Management Service]
        FinanceSvc[Reconciliation & Finance]
        QuerySvc[History Query / Reporting API]
        Worker[Scheduler / Batch Workers]
    end

    subgraph DATA[Data Zone]
        OLTP[(Operational DB)]
        Ledger[(Immutable Transaction Ledger)]
        Cache[(Redis / Distributed Cache)]
        MQ[(Message Broker)]
        DWH[(Reporting DB / DWH)]
        Object[(File/Object Storage)]
    end

    subgraph CDE[PCI Cardholder Data Environment]
        Vault[Token/Card Data Vault]
        HSM[HSM / KMS]
        SecureConnector[PCI Payment Connector]
    end

    subgraph EXT[External]
        MPGS[MPGS]
        NAPAS[NAPAS]
        ACQ[Acquirer]
        MDM[MDM/Terminal Vendor]
    end

    WAF --> APIGW
    DEVGW --> TxSvc
    APIGW --> MerchantSvc
    APIGW --> FareSvc
    APIGW --> TxSvc
    TxSvc --> RiskSvc --> ConnectorSvc
    ConnectorSvc --> SecureConnector
    SecureConnector <--> Vault
    SecureConnector <--> HSM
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
    FinanceSvc --> Object
    QuerySvc --> DWH
    DeviceSvc <--> MDM
```

## 8.1. Bắt đầu modular monolith hay microservices?

**Khuyến nghị thực tế:**

- MVP nhỏ, một gateway, một operator: bắt đầu bằng **modular monolith** nhưng chia module và schema rõ ràng.
- Tách sớm các boundary có rủi ro/tải khác biệt: Payment Connector/CDE, Device Gateway, Reconciliation Worker.
- Chỉ tách toàn bộ microservices khi có nhu cầu scale, ownership team hoặc compliance rõ ràng.

---

# 9. Security Boundary và dữ liệu thẻ

**Nguồn PDF:** trang 20, 31, 191-192.

```mermaid
flowchart LR
    Terminal[Terminal/Web/App]
    TokenRef[Token/PAR/Masked PAN]
    Business[Business Services<br/>Fare, Journey, Reporting]
    CDE[CDE<br/>Secure Connector + Vault + HSM]
    Gateway[MPGS/NAPAS/Acquirer]

    Terminal -->|Encrypted EMV/Card Data| CDE
    CDE -->|Token/PAR/Masked PAN only| Business
    Business -->|Payment intent + token reference| CDE
    CDE --> Gateway
    Gateway --> CDE
    CDE -->|Normalized result, no sensitive auth data| Business
```

Nguyên tắc:

- Không lưu CVV/CVC, PIN/PIN block, track data hoặc sensitive authentication data sau authorization;
- Tách card data càng sớm càng tốt khỏi hệ thống không cần dùng;
- Business service nên dùng `payment_instrument_id`, token, PAN hash hoặc PAR;
- Secret của gateway lưu trong Vault/HSM/KMS, không nằm trong source code;
- Log phải mask payload và không ghi raw EMV cryptogram/PAN;
- Terminal dùng mTLS/device certificate, anti-replay sequence và signed config.

---

# 10. Luồng cấu hình và publish runtime profile

**Nguồn PDF:** trang 16-18, 21, 24, 27.

```mermaid
sequenceDiagram
    autonumber
    participant Admin as Merchant Admin
    participant Config as Merchant Config Service
    participant Approval as Maker-Checker Approval
    participant Store as Versioned Config Store
    participant Bus as Event Bus
    participant Tx as Transaction Service
    participant Risk as Risk Engine
    participant Pay as Payment Connector
    participant Device as Device Management

    Admin->>Config: Tạo/sửa Merchant, MID, TID, routing, fare, risk
    Config->>Config: Validate MCC, MID, credential reference, effective time
    Config->>Approval: Gửi phê duyệt
    Approval-->>Config: Approved
    Config->>Store: Lưu version mới
    Config->>Bus: ConfigPublished(version)
    Bus-->>Tx: Refresh routing/profile
    Bus-->>Risk: Refresh risk rules
    Bus-->>Pay: Refresh connector references
    Bus-->>Device: Publish terminal/fare/list profile
    Device-->>Config: Ack theo TID và version
```

**[Đề xuất kỹ thuật]** Mọi cấu hình ảnh hưởng tài chính phải có:

- `version`;
- `effective_from`;
- `effective_to`;
- maker-checker;
- audit diff;
- canary rollout;
- rollback.

---

# 11. Transaction Runtime Pipeline

**Nguồn PDF:** trang 25-31.

```mermaid
sequenceDiagram
    autonumber
    participant Ch as Channel/Terminal
    participant API as API/Device Gateway
    participant TP as Transaction Orchestrator
    participant Cfg as Config Cache
    participant Risk as Risk Engine
    participant Pay as Payment Connector
    participant PSP as MPGS/NAPAS/Acquirer
    participant Hist as Transaction Ledger
    participant Event as Event Bus

    Ch->>API: Payment/Tap request + idempotency key
    API->>API: Authenticate, authorize, rate limit, anti-replay
    API->>TP: Canonical request
    TP->>Hist: Create RECEIVED record
    TP->>Cfg: Resolve merchant/service/MID/routing
    Cfg-->>TP: Runtime profile
    TP->>Risk: Evaluate transaction context

    alt Rejected by risk
        Risk-->>TP: REJECT + reason
        TP->>Hist: Mark DECLINED
        TP-->>API: Rejected
        API-->>Ch: Response
    else Allowed
        Risk-->>TP: ALLOW/WARN + route constraints
        TP->>Pay: Authorize/Verify/Pay
        Pay->>PSP: Provider-specific request
        PSP-->>Pay: Provider response
        Pay-->>TP: Normalized result
        TP->>Hist: Persist provider ref + state
        TP->>Event: Publish PaymentResult
        TP-->>API: Canonical response
        API-->>Ch: Response
    end
```

## 11.1. Canonical request

Một canonical model giúp channel không phụ thuộc API từng gateway:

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

# PHẦN III - MERCHANT, ROUTING, RISK VÀ E-COMMERCE

# 12. Merchant Data Model: MID, TID, MCC và Service ID

**Nguồn PDF:** trang 15-17.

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

**Rule quan trọng trong PDF:** Service ID và MID dùng cho routing phải có cùng MCC.

## 12.1. Sai lầm thường gặp

- Dùng một MID cho mọi service dù hợp đồng/acquirer không cho phép;
- Hard-code MID trong source;
- Không version routing profile;
- Dùng TID như device ID duy nhất trong khi terminal có thể được thay phần cứng;
- Cho client tự truyền `merchantId` và tin tưởng tuyệt đối, gây cross-tenant access.

---

# 13. Routing Engine

**Nguồn PDF:** trang 16, 20, 26, 29.

Tài liệu nêu hai chiến lược cơ bản:

- **Round Robin:** luân phiên giữa các MID phù hợp;
- **First-in-list/Priority:** dùng route ưu tiên cho tới khi chạm volume/fee threshold rồi chuyển route khác.

```mermaid
flowchart TD
    A[Nhận transaction] --> B[Resolve Service ID + Card Type + Currency]
    B --> C{Domestic hay International?}
    C -->|Domestic| D[Chọn NAPAS/domestic routes]
    C -->|International| E[Chọn MPGS/other international routes]
    D --> F[Filter MID cùng MCC và đang ACTIVE]
    E --> F
    F --> G[Filter theo scheme/currency/operation]
    G --> H[Filter connector health/circuit breaker]
    H --> I[Áp dụng risk route constraints]
    I --> J{Routing strategy}
    J -->|Round Robin| K[Chọn route kế tiếp]
    J -->|Priority/Threshold| L[Chọn route ưu tiên còn quota]
    K --> M[Lock/record routing decision]
    L --> M
    M --> N[Gọi gateway]
```

## 13.1. Pseudocode tham khảo

```text
candidates = routes
  .filter(active)
  .filter(route.mcc == service.mcc)
  .filter(supports(cardScheme, currency, operation))
  .filter(connectorHealth != OPEN_CIRCUIT)
  .filter(riskConstraints)

if candidates.empty:
    return NO_ELIGIBLE_ROUTE

route = strategy.select(candidates, transactionContext)
recordRoutingDecision(transactionId, route, profileVersion)
return route
```

## 13.2. Routing không chỉ tối ưu phí

**[Đề xuất kỹ thuật]** Score nên cân bằng:

- Success rate;
- Latency;
- Processing fee;
- Scheme/card coverage;
- Provider health;
- Contract volume commitment;
- Risk/fraud profile;
- Reconciliation quality.

Không nên tự động fallback sang gateway khác khi trạng thái giao dịch đầu tiên là `UNKNOWN`; có thể gây double charge. Trước hết phải inquiry hoặc đợi callback/reconciliation.

---

# 14. Risk Engine

**Nguồn PDF:** trang 20-21 và 30.

```mermaid
flowchart LR
    TX[Transaction Context]
    LIST[Positive/Negative Lists]
    VEL[Velocity Counters]
    AUTH[3DS/Payer Authentication]
    GEO[BIN/IP/Country Rules]
    CUSTOM[Custom Merchant Rules]
    ENGINE[Risk Rule Engine]
    RESULT{Decision}

    TX --> ENGINE
    LIST --> ENGINE
    VEL --> ENGINE
    AUTH --> ENGINE
    GEO --> ENGINE
    CUSTOM --> ENGINE
    ENGINE --> RESULT
    RESULT -->|ALLOW| A[Continue]
    RESULT -->|WARN/REVIEW| W[Continue + flag]
    RESULT -->|REJECT| R[Stop]
    RESULT -->|REQUIRE_ACTION| X[3DS / route constraint / manual review]
```

## 14.1. Rule categories trong PDF

- Card/BIN/email/mobile good list;
- Card/BIN/email/country/IP bad list;
- Daily/weekly/monthly transaction count;
- Daily/weekly/monthly spend amount;
- Merchant-specific threshold;
- Payer authentication;
- Custom rules.

## 14.2. Mẫu rule object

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

**[Đề xuất kỹ thuật]** Risk decision phải lưu `rule_id`, `version`, input fingerprint và result để tra soát.

---

# 15. Payment Connector, Idempotency và trạng thái UNKNOWN

## 15.1. Vì sao cần adapter?

MPGS, NAPAS và từng acquirer trả field/response code khác nhau. Transaction Orchestrator chỉ nên nhìn canonical result:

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

## 15.2. Timeout không đồng nghĩa thất bại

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
    UNKNOWN --> REVERSAL_PENDING: Hết thời gian chờ nghiệp vụ (Timeout Expired)

    REVERSAL_PENDING --> REVERSED: Thực hiện Hủy giữ tiền thành công (Reversal)

    APPROVED --> CAPTURED: Quyết toán / Thu tiền (Capture)
    APPROVED --> REVERSED: Hủy giao dịch (Refund / Void)
```

Khi request timeout:

1. Không gửi lại mù với transaction ID mới;
2. Dùng idempotency/provider transaction ID;
3. Gọi retrieve/inquiry nếu gateway hỗ trợ;
4. Chờ webhook/callback trong cửa sổ hợp lý;
5. Nếu có khả năng authorization đã thành công nhưng nghiệp vụ đã hủy, gửi reversal/void đúng rule.

---

# 16. MPGS E-commerce Integration Models

**Nguồn PDF:** trang 34-36.

| Model | Ai thu card data? | PCI scope tương đối | Mức kiểm soát UI |
|---|---|---:|---:|
| Hosted Checkout | MPGS-hosted checkout | Thấp hơn | Thấp |
| Hosted Session | Browser/app gửi card data trực tiếp vào session của MPGS | Trung bình | Cao hơn |
| Direct Payment | Merchant/MPMS trực tiếp nhận card data | Cao | Cao nhất |

```mermaid
flowchart TB
    A[Chọn integration model]
    A --> B{Có cần tự kiểm soát toàn bộ payment form?}
    B -->|Không| C[Hosted Checkout]
    B -->|Có| D{Đã đạt và vận hành PCI DSS phù hợp?}
    D -->|Chưa| E[Hosted Session]
    D -->|Có| F[Direct Payment]
```

**Khuyến nghị cho đội mới:** bắt đầu Hosted Checkout/Hosted Session để giảm phạm vi card data. Chỉ dùng Direct Payment khi có lý do business và năng lực PCI rõ ràng.

---

# 17. 3DS Authentication Flow

**Nguồn PDF:** trang 37-38.

```mermaid
sequenceDiagram
    autonumber
    participant U as Cardholder
    participant UI as Web/App
    participant M as MPMS
    participant G as MPGS
    participant DS as 3DS Directory Server
    participant ACS as Issuer ACS

    U->>UI: Nhập/chọn thẻ
    UI->>M: Yêu cầu tạo payment session
    M->>G: CREATE_SESSION
    G-->>M: session.id
    M-->>UI: session.id/config
    UI->>G: UPDATE_SESSION card data
    G-->>UI: Session updated
    UI->>M: Session ready
    M->>G: INITIATE_AUTHENTICATION
    G->>DS: Kiểm tra BIN/3DS enrollment
    DS-->>G: 3DS method/challenge data
    G-->>M: Authentication initiation result

    alt Frictionless
        M->>G: AUTHENTICATE_PAYER
        G->>ACS: Authenticate
        ACS-->>G: Successful without OTP
        G-->>M: Authentication result
    else Challenge
        M-->>UI: Challenge URL/data
        UI->>ACS: OTP/biometric challenge
        ACS-->>UI: Result
        UI->>M: Challenge completed
        M->>G: Retrieve/authenticate result
        G-->>M: Authentication result
    end

    alt Authentication successful
        M->>G: VERIFY/AUTHORIZE/PAY
        G-->>M: Payment result
    else Failed
        M-->>UI: Stop payment
    end
```

---

# 18. Financial Processing, Reconciliation và Settlement

**Nguồn PDF:** trang 23-24 và 32.

```mermaid
sequenceDiagram
    autonumber
    participant Tx as Transaction Ledger
    participant Acq as Acquirer/Gateway File
    participant Rec as Reconciliation Engine
    participant Fin as Financial Engine
    participant Ops as Operations Portal

    Tx->>Rec: Internal transaction records
    Acq->>Rec: Daily reconciliation/settlement file
    Rec->>Rec: Match by providerRef/order/amount/date

    alt Matched and settled
        Rec->>Fin: Mark MATCHED_SETTLED
    else Matched but unsettled
        Rec->>Fin: Mark MATCHED_UNSETTLED
    else Merchant only
        Rec->>Ops: Exception - provider missing
    else Provider only
        Rec->>Ops: Exception - internal record missing
    end

    Fin->>Fin: Calculate fee, commission, merchant payable
    Fin-->>Ops: Reconcile/settlement report
```

## 18.1. Công thức trong tài liệu

- Merchant transaction amount = merchant settlement amount + acquirer processing fee.
- Service transaction amount = service-provider settlement + merchant service fee.
- Revenue chênh lệch = phí thu service provider - phí trả acquirer.

**[Đề xuất kỹ thuật]** Không chỉ lưu số dư cuối. Dùng ledger entry bất biến để giải thích từng khoản:

```text
DEBIT  passenger_receivable      32,000
CREDIT merchant_fare_revenue     30,800
CREDIT acquirer_fee_payable       1,200
```

---

# PHẦN IV - TRANSIT PAYMENT CHO BUS/METRO

# 19. Các object nghiệp vụ transit

| Object | Ý nghĩa |
|---|---|
| Tap Event | Một lần card/device chạm validator/gate |
| Journey | Cặp tap-in/tap-out hoặc một chuyến bus |
| Fare Calculation | Kết quả tính giá cho journey |
| Aggregation Cycle | Nhóm nhiều journey để thu một lần |
| Debt | Khoản phải thu do payment thất bại |
| Deny List Entry | Chặn payment account tại terminal |
| Debt Recovery Attempt | Một lần thử thu nợ |
| FRR/SLL Claim | Record liability/claim theo scheme rule |
| Terminal Profile | EMV, fare, deny-list và app version tại thiết bị |

```mermaid
flowchart LR
    TAPIN[Tap-in] --> JOURNEY[Journey Open]
    TAPOUT[Tap-out] --> JOURNEY
    JOURNEY --> FARE[Fare Calculation]
    FARE --> AGG[Aggregation Cycle]
    AGG --> PAYMENT[Authorize/Capture]
    PAYMENT -->|Success| CLOSED[Paid/Closed]
    PAYMENT -->|Fail| DEBT[Debt]
    DEBT --> DENY[Deny List]
    DEBT --> RECOVERY[Debt Recovery]
```

---

# 20. Known Fare và Aggregated Fare

## 20.1. Known Fare

Giá đã biết tại thời điểm chạm/thanh toán, thường phù hợp bus vé cố định hoặc retail-like transaction.

```text
Tap -> biết giá 10.000 -> authorize/pay 10.000 -> cho đi
```

Mastercard gọi nhóm flow trong tài liệu là **Retail-Like Acceptance**; Visa dùng **Known Fare Transaction (KFT)**.

## 20.2. Aggregated Fare

Giá chưa biết hoặc muốn gom nhiều chuyến:

```text
Tap-in -> nominal authorization/verify -> đi lại -> tap-out -> tính giá
-> có thể gom thêm journey -> authorize/capture tổng tiền
```

Mastercard dùng **PAYG**; Visa dùng **MTT**.

---

# 21. Bus và Metro khác nhau như thế nào?

| Tiêu chí | Bus | Metro |
|---|---|---|
| Tap pattern | Có thể chỉ tap-on hoặc tap-on/tap-off | Thường tap-in và tap-out |
| Fare | Có thể flat fare/known fare | Thường phụ thuộc ga vào-ra, khoảng cách, thời gian |
| Gate decision | Validator báo accept/decline | Gate cần quyết định mở/không mở rất nhanh |
| Missing tap | Có thể ít phức tạp hơn | Missing tap-out/tap-in cần default/max fare hoặc exception |
| Device | Validator trên xe, GPS | Gate cố định theo station, nhiều lane |
| Offline | Xe bus có kết nối không ổn định | Ga có hạ tầng tốt hơn nhưng vẫn cần offline fallback |

---

# 22. Mastercard Retail-Like - Real-time Authorization

**Nguồn PDF:** trang 68-72.

```mermaid
sequenceDiagram
    autonumber
    participant P as Passenger
    participant T as Terminal
    participant F as Fare Management
    participant X as Transaction/Payment
    participant G as MPGS/Acquirer
    participant I as Issuer

    P->>T: Tap card
    T->>T: Check expiry, deny list, CDA
    T->>F: Create fare/tap request
    F->>X: Authorize known fare
    X->>G: AUTH/PAY request
    G->>I: Authorization
    I-->>G: Approve/Decline
    G-->>X: Result
    X-->>F: Normalized result
    F-->>T: Accept/Decline
    T-->>P: Cho phép hoặc từ chối đi
```

**Ưu điểm:** quyết định dựa trên issuer ngay.  
**Nhược điểm:** latency mạng làm chậm boarding/gate.

---

# 23. Deferred Authorization

**Nguồn PDF:** trang 73-77 và 106-110.

Deferred authorization dùng kiểm tra offline/local trước để cải thiện trải nghiệm. Back office gửi authorization sau.

```mermaid
sequenceDiagram
    autonumber
    participant P as Passenger
    participant T as Terminal
    participant B as Transit Back Office
    participant G as Gateway
    participant I as Issuer

    P->>T: Tap card
    T->>T: Expiry + deny list + CDA + offline rules

    alt Local reject
        T-->>P: Reject immediately
    else Local accept
        T-->>P: Accept/open gate
        T->>B: Upload tap/EMV data
        B->>G: Deferred authorization
        G->>I: Authorization
        I-->>G: Approve/Decline
        G-->>B: Result

        alt Declined
            B->>B: Create debt
            B->>B: Add/update deny list if business decline
        else Approved
            B->>B: Continue capture/aggregation lifecycle
        end
    end
```

**Rule từ PDF:** không đưa thẻ vào deny list nếu decline do lỗi kỹ thuật.

---

# 24. Mastercard PAYG Metro - Tap-in/Tap-out

**Nguồn PDF:** trang 60, 134-142 và 170.

```mermaid
sequenceDiagram
    autonumber
    participant P as Passenger
    participant IN as Entry Gate
    participant OUT as Exit Gate
    participant F as Fare/Journey Service
    participant T as Transaction Service
    participant M as MPGS
    participant I as Issuer

    P->>IN: Tap-in
    IN->>IN: Local expiry/deny/CDA checks
    IN->>F: TAP_IN event
    F->>F: Open journey + aggregation cycle

    alt First tap of aggregation
        F->>T: Initial nominal authorization
        T->>M: AUTHORIZE nominal amount
        M->>I: Authorization
        I-->>M: Approve/Decline
        M-->>T: Result
        T-->>F: Initial validation result
    end

    F-->>IN: Accept/open gate according to policy
    P->>OUT: Tap-out
    OUT->>F: TAP_OUT event
    F->>F: Match journey and calculate fare
    F->>F: Add fare to aggregation

    alt Aggregation remains open
        F-->>OUT: Close journey, wait for more trips
    else Aggregation closes
        F->>T: Capture total aggregated fare
        T->>M: CAPTURE total amount
        M-->>T: Capture result
        T-->>F: Paid or debt
    end
```

## 24.1. Những rule đáng chú ý từ PDF

- First tap dùng nominal amount do thị trường/acquirer thống nhất;
- Aggregation tối đa được nêu là 14 ngày cho Mastercard trong phần triển khai;
- Tổng aggregation không vượt scheme/market limit để nhận chargeback protection;
- Cần ATC update định kỳ theo yêu cầu scheme;
- Debt recovery và FRR là phần bắt buộc khi hỗ trợ deferred/aggregated transit.

> Các con số limit trong PDF phản ánh đề xuất/mandate tại thời điểm tài liệu được lập. Phải xác nhận lại với Mastercard/acquirer trước production.

---

# 25. Visa MTT Metro

**Nguồn PDF:** trang 61, 161-170.

Tài liệu mô tả MTT với bước `VERIFY` cho payment account mới, sau đó authorize/capture aggregated fare.

```mermaid
sequenceDiagram
    actor P as 👤 Hành khách
    participant GATE as 🚪 Cổng Metro
    participant F as 🧮 Fare Engine
    participant T as ⚙️ Transaction Engine
    participant MPGS as 🏦 Payment Gateway
    participant I as 🏛️ Issuer Bank

    Note over P, I: 🔹 GIAI ĐOẠN 1: QUẸT VÀO (TAP-IN) & XÁC THỰC THẺ

    P->>GATE: Quẹt thẻ vào (Tap-in)
    GATE->>F: Gửi TAP_IN (Token / PAR)
    F->>T: Yêu cầu Verify tài khoản
    T->>MPGS: Gọi VERIFY 0đ
    MPGS->>I: Chuyển yêu cầu tới Issuer
    I-->>MPGS: Phản hồi Verified / Declined
    MPGS-->>T: Trả kết quả về MPMS

    alt Verified / Chính sách cho phép
        T-->>F: Thẻ hợp lệ
        F-->>GATE: Trả lệnh Mở cổng
        F->>F: Tạo Journey & Chu kỳ gom
        GATE-->>P: Mở cổng xoay (Open Gate)
    else Failed / Thẻ từ chối
        T-->>F: Thẻ không hợp lệ
        F-->>GATE: Từ chối mở cổng (Reject)
        GATE-->>P: Báo lỗi & Giữ cổng đóng
    end

    Note over P, GATE: 🚆 GIAI ĐOẠN 2: HÀNH TRÌNH TÀU METRO

    Note over P, I: 🔹 GIAI ĐOẠN 3: QUẸT RA (TAP-OUT) & GOM TIỀN (CAPTURE)

    P->>GATE: Quẹt thẻ ra (Tap-out)
    GATE->>F: Gửi TAP_OUT
    F->>F: So khớp hành trình & Tính giá vé<br/>Cộng dồn vào Chu kỳ gom
    F->>T: Lệnh thu tổng tiền gom
    T->>MPGS: Gọi API AUTHORIZE + CAPTURE
    MPGS->>I: Chuyển yêu cầu xử lý tài chính
    I-->>MPGS: Phản hồi phê duyệt
    MPGS-->>T: Thu tiền thành công

    alt Approved / Thành công
        T-->>F: Gạch nợ thành công (PAID)
        F->>F: Đóng Journey & Aggregation
    else Declined / Từ chối
        T-->>F: Ghi nhận Nợ (Create Debt)
        F->>F: Đưa vào Deny List & Truy thu (MIDR)
    end
```

**Điểm cần xác nhận:** field/indicator và transaction context của Visa phải theo tài liệu chính thức của acquirer/Visa, không suy ra từ tên field Mastercard trong slide.

---

# 26. Aggregation State Machine

```mermaid
stateDiagram-v2
    [*] --> NONE
    NONE --> OPEN: First eligible tap
    OPEN --> JOURNEY_ACTIVE: Tap-in
    JOURNEY_ACTIVE --> OPEN: Tap-out + fare added
    OPEN --> READY_TO_CLOSE: Time/amount/journey limit reached
    OPEN --> READY_TO_CLOSE: Manual/scheduled close
    READY_TO_CLOSE --> AUTHORIZING
    AUTHORIZING --> CAPTURING: Authorization approved
    AUTHORIZING --> DEBT: Authorization declined/failed
    CAPTURING --> PAID: Capture successful
    CAPTURING --> UNKNOWN: Timeout
    UNKNOWN --> PAID: Inquiry/callback confirms
    UNKNOWN --> DEBT: Confirmed failure
    PAID --> CLOSED
    DEBT --> CLOSED: Debt record linked
```

## 26.1. Điều kiện đóng aggregation

**[Đề xuất kỹ thuật]** cấu hình được theo scheme/merchant:

- Hết thời gian;
- Đạt số journey tối đa;
- Đạt amount threshold;
- Card có pattern rủi ro;
- Passenger yêu cầu settle;
- Service day kết thúc;
- Scheme-specific rule.

---

# 27. Journey State Machine

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> TAPPED_IN
    TAPPED_IN --> TAPPED_OUT: Valid exit tap
    TAPPED_IN --> INCOMPLETE: Missing tap-out / timeout
    TAPPED_OUT --> FARE_CALCULATED
    INCOMPLETE --> FARE_CALCULATED: Apply default/max fare policy
    FARE_CALCULATED --> AGGREGATED
    AGGREGATED --> PAID
    AGGREGATED --> DEBT
    PAID --> CLOSED
    DEBT --> CLOSED
```

Các policy cần khách hàng chốt:

- Missing tap-in;
- Missing tap-out;
- Chuyển tuyến;
- Maximum journey duration;
- Daily/weekly cap;
- Free/discount passenger;
- Fare adjustment/refund.

---

# 28. Deny List Management

**Nguồn PDF:** trang 48, 63, 188-189.

```mermaid
flowchart TD
    A[Authorization declined] --> B{Technical decline?}
    B -->|Yes| C[Không deny-list; retry/inquiry/monitor]
    B -->|No| D[Classify response code]
    D --> E[Create/Update debt]
    E --> F[Create deny-list entry by token/PAR/hash]
    F --> G[Publish new list version]
    G --> H[Terminal/Concentrator downloads]
    H --> I[Acknowledge version]
    I --> J[Card blocked at next tap]

    K[Debt recovery approved] --> L[Remove deny-list entry]
    L --> M[Publish new version]
    M --> N[Terminal receives removal]
```

Yêu cầu từ trang 188:

- Back office phải đưa thẻ vào deny list và phân phối tới terminal/middle office trong 60 phút sau issuer decline liên quan;
- Không deny-list nếu decline do technical reason;
- Link entry với PAR nếu có;
- Khi debt recovery approved, remove và phân phối thay đổi trong 60 phút.

**[Đề xuất kỹ thuật]** Deny list nên có:

```text
entry_id, payment_account_ref, reason_category, source_transaction_id,
status, version_added, version_removed, effective_from, expires_at,
created_by, rule_version, audit_metadata
```

---

# 29. Debt Recovery Lifecycle

**Nguồn PDF:** trang 62-65, 84-89, 118-122, 143-148, 171-176.

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> SCHEDULED
    SCHEDULED --> ATTEMPTING
    ATTEMPTING --> RECOVERED: Approved
    ATTEMPTING --> TEMP_RECOVERABLE: Retryable decline
    ATTEMPTING --> UNRECOVERABLE: Permanent decline
    ATTEMPTING --> TECHNICAL_RETRY: Timeout/system error
    TECHNICAL_RETRY --> SCHEDULED
    TEMP_RECOVERABLE --> SCHEDULED: Retry policy allows
    TEMP_RECOVERABLE --> UNRECOVERABLE: Attempts exhausted
    UNRECOVERABLE --> FRR_SLL_ELIGIBLE: Scheme rules satisfied
    UNRECOVERABLE --> MERCHANT_LIABILITY: Not claimable
    FRR_SLL_ELIGIBLE --> CLAIMED
    RECOVERED --> CLOSED
    CLAIMED --> CLOSED
    MERCHANT_LIABILITY --> WRITTEN_OFF
```

## 29.1. Các kênh thu nợ trong PDF

1. Merchant-initiated scheduler;
2. Cardholder tap tại attended/unattended terminal;
3. App/web portal;
4. Call center/service desk;
5. Card-present hoặc card-not-present tùy flow.

## 29.2. Scheduler đề xuất

```mermaid
flowchart TD
    A[Debt due for attempt] --> B{Reached max attempts/expiry?}
    B -->|Yes| C[Classify unrecoverable/not claimable]
    B -->|No| D[Create idempotent recovery attempt]
    D --> E[AUTHORIZE debt amount]
    E --> F{Result}
    F -->|Approved| G[Capture if required]
    G --> H[Mark recovered + remove deny list]
    F -->|Retryable decline| I[Calculate next attempt time]
    I --> A
    F -->|Permanent decline| C
    F -->|Technical/unknown| J[Inquiry and safe retry]
    J --> A
```

Trang 189 nêu khuyến nghị Mastercard tối đa ba lần thử mỗi tuần và không retry vô hạn. Trang khác trong flow có số lần/cửa sổ khác theo response classification. Vì vậy retry policy phải **scheme-configurable**, không hard-code.

---

# 30. FRR và SLL

**Nguồn PDF:** trang 65, 90-92, 123-125, 149-151, 177-179.

FRR/SLL là cơ chế chia sẻ liability cho giao dịch transit đầu tiên không được approve trong một số điều kiện. Đây không phải debt recovery thông thường.

```mermaid
flowchart TD
    A[Authorization failed] --> B[Debt recovery attempts]
    B --> C{Recovered?}
    C -->|Yes| D[Close debt + remove deny list]
    C -->|No| E{Response class và scheme rules eligible?}
    E -->|No| F[Merchant liability / write-off]
    E -->|Yes| G[Create FRR/SLL claim/presentment]
    G --> H[Claim processed]
    H --> I[Debt financial exposure handled]
    I --> J[Card vẫn có thể nằm deny list]
    J --> K[Non-zero recovery/verification required before removal]
```

**Điểm quan trọng trong PDF:** thu được tiền qua FRR không tự động có nghĩa thẻ được bỏ khỏi deny list. Muốn cho thẻ đi lại, cần non-zero debt recovery/verification theo rule.

---

# 31. Zero Debt Recovery

**Nguồn PDF:** trang 93-98, 126-131, 152-158, 180-186.

Mục tiêu: kiểm tra trạng thái payment account và hỗ trợ gỡ deny list, sau đó void/reversal giao dịch kiểm tra khi phù hợp.

```mermaid
sequenceDiagram
    autonumber
    participant P as Passenger
    participant C as Call Center/Service Desk
    participant F as Fare/Debt Service
    participant T as Transaction Service
    participant G as Gateway/Issuer
    participant L as Deny List Service

    P->>C: Yêu cầu xử lý thẻ đang bị chặn
    C->>F: Query debt/card status
    F-->>C: Outstanding debt / deny reason
    C->>F: Initiate recovery/verification
    F->>T: AUTHORIZE debt or nominal/non-zero amount
    T->>G: Authorization
    G-->>T: Approved/Declined

    alt Approved and debt settled
        T-->>F: Success
        F->>L: Remove deny-list entry
        L-->>F: New list version
        opt Verification amount must be released
            F->>T: VOID/REVERSAL target transaction
            T->>G: VOID/REVERSAL
            G-->>T: Result
        end
        F-->>C: Card eligible after sync
    else Declined
        T-->>F: Failure
        F-->>C: Keep deny-list; explain next action
    end
```

---

# 32. Terminal Offline và Store-and-Forward

Tài liệu nhấn mạnh deferred authorization, CDA, deny list và terminal sync. Dưới đây là **[Đề xuất kỹ thuật]** cho flow offline an toàn.

```mermaid
flowchart TD
    A[Passenger taps] --> B[Verify device clock, card expiry, CDA]
    B --> C{Deny list local hit?}
    C -->|Yes| D[Reject]
    C -->|No| E{Network available?}
    E -->|Yes| F[Online/deferred policy call]
    E -->|No| G{Offline risk policy allows?}
    G -->|No| D
    G -->|Yes| H[Accept/open gate]
    H --> I[Write signed offline journal]
    I --> J[Increment monotonic sequence]
    J --> K[Reconnect]
    K --> L[Upload batch with idempotency]
    L --> M[Back office validates signature/order]
    M --> N[Process authorization/aggregation]
```

Terminal journal cần:

- Device ID/TID;
- Monotonic sequence;
- Tap timestamp và secure clock status;
- Card token/hash/PAR reference;
- EMV data cần thiết trong phạm vi cho phép;
- Gate decision và rule version;
- Signature/MAC;
- Upload status.

---

# 33. Device Management Flow

**Nguồn PDF:** trang 49-50 và 193.

```mermaid
sequenceDiagram
    autonumber
    participant Ops as Device Operator
    participant DMS as Device Management
    participant MDM as MDM Server
    participant T as Terminal
    participant Mon as Monitoring

    T->>DMS: Heartbeat, app/firmware/list/profile versions
    DMS->>Mon: Health metrics/events
    Ops->>DMS: Publish app/profile/list version
    DMS->>DMS: Validate approval and target group
    DMS->>MDM: Create deployment job
    MDM->>T: Download signed package/config
    T->>T: Verify signature and compatibility

    alt Successful
        T-->>MDM: Installed + active version
        MDM-->>DMS: Success acknowledgement
    else Failed
        T-->>MDM: Error code/log
        MDM-->>DMS: Failed
        DMS->>MDM: Rollback/cancel according to policy
    end
```

---

# PHẦN V - THIẾT KẾ CHO ĐỘI LẬP TRÌNH

# 34. Domain Model tổng thể

```mermaid
erDiagram
    MERCHANT ||--o{ SERVICE : owns
    MERCHANT ||--o{ MID : has
    SERVICE ||--o{ TERMINAL : uses
    SERVICE ||--o{ FARE_POLICY : configures
    TERMINAL ||--o{ TAP_EVENT : produces
    PAYMENT_ACCOUNT ||--o{ TAP_EVENT : used_for
    TAP_EVENT }o--|| JOURNEY : belongs_to
    JOURNEY }o--|| AGGREGATION : aggregates_into
    AGGREGATION ||--o{ PAYMENT_ORDER : creates
    PAYMENT_ORDER ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT_ATTEMPT ||--o{ PROVIDER_MESSAGE : exchanges
    PAYMENT_ORDER ||--o| DEBT : may_create
    DEBT ||--o{ DEBT_RECOVERY_ATTEMPT : retried_by
    PAYMENT_ACCOUNT ||--o{ DENY_LIST_ENTRY : may_have
    DEBT ||--o| FRR_SLL_CLAIM : may_generate
    PAYMENT_ATTEMPT ||--o{ LEDGER_ENTRY : posts
    RECONCILIATION_BATCH ||--o{ RECONCILIATION_ITEM : contains
    PAYMENT_ATTEMPT ||--o{ RECONCILIATION_ITEM : matched_by
```

## 34.1. Bounded context đề xuất

| Context | Aggregate root chính | Giao tiếp |
|---|---|---|
| Merchant Configuration | Merchant, Service, RoutingProfile | Config events/API |
| Transit | Journey, FarePolicy, Aggregation | Events + synchronous fare API |
| Payment | PaymentOrder, PaymentAttempt | Gateway adapters/events |
| Risk | RiskEvaluation, ListEntry | Synchronous evaluation + list events |
| Debt | Debt, RecoveryAttempt, Claim | Scheduler/events/payment commands |
| Device | Device, DeploymentJob | mTLS/device protocol |
| Finance | Ledger, ReconciliationBatch | Batch/file/events |
| Identity | User, Role, Scope | OIDC + authorization API |

---

# 35. Payment Order và Payment Attempt

Không nên dùng một table `transaction` cho mọi thứ. Tách:

- **PaymentOrder:** ý định nghiệp vụ cần thu bao nhiêu, vì journey/aggregation nào;
- **PaymentAttempt:** từng lần gọi provider;
- **ProviderMessage:** request/response đã mask;
- **LedgerEntry:** tác động tài chính;
- **ReconciliationItem:** kết quả đối chiếu.

```mermaid
flowchart LR
    O[PaymentOrder 32,000 VND]
    A1[Attempt 1 - MPGS - UNKNOWN]
    A2[Inquiry - MPGS - APPROVED]
    C[Capture - SUCCESS]
    R[Reconciliation - MATCHED]
    S[Settlement - SETTLED]

    O --> A1 --> A2 --> C --> R --> S
```

---

# 36. State Machine chuẩn hóa

## 36.1. Payment Order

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
    CAPTURED --> REFUNDED
```

## 36.2. Deny list entry

```mermaid
stateDiagram-v2
    [*] --> PENDING_PUBLISH
    PENDING_PUBLISH --> ACTIVE: Version published
    ACTIVE --> PENDING_REMOVAL: Debt recovered/verified
    PENDING_REMOVAL --> REMOVED: Removal version acknowledged
    ACTIVE --> EXPIRED: Policy expiry
```

---

# 37. API Design

## 37.1. External/Device APIs

| API | Mục đích |
|---|---|
| `POST /v1/taps` | Nhận tap-in/tap-out |
| `GET /v1/taps/{id}` | Query trạng thái tap |
| `POST /v1/journeys/{id}/adjustments` | Điều chỉnh journey có kiểm soát |
| `GET /v1/fare-profiles/{version}` | Terminal tải fare profile |
| `GET /v1/deny-lists/{version}` | Terminal tải list delta/full |
| `POST /v1/devices/heartbeat` | Device health/version |
| `POST /v1/inspections/validate` | Inspector kiểm tra check-in |

## 37.2. Payment APIs

| API | Mục đích |
|---|---|
| `POST /v1/payment-orders` | Tạo payment intent |
| `POST /v1/payment-orders/{id}/authorize` | Authorization |
| `POST /v1/payment-orders/{id}/capture` | Capture |
| `POST /v1/payment-attempts/{id}/inquiry` | Xác minh UNKNOWN |
| `POST /v1/payment-attempts/{id}/reverse` | Reversal |
| `POST /v1/payments/{id}/refunds` | Refund |
| `GET /v1/payment-orders/{id}` | Query canonical state |

## 37.3. Debt APIs

| API | Mục đích |
|---|---|
| `POST /v1/debts/{id}/attempts` | Thử thu nợ thủ công/system |
| `POST /v1/debts/{id}/zero-debt-verifications` | Verification/recovery flow |
| `POST /v1/debts/{id}/claims` | FRR/SLL claim command |
| `GET /v1/clients/{id}/debts` | Passenger portal/query |

## 37.4. Mẫu tap request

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

## 37.5. Mẫu response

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

# 38. Idempotency và chống duplicate

Mỗi command có tác động tài chính phải có idempotency key.

```mermaid
sequenceDiagram
    participant C as Client/Terminal
    participant API as API
    participant DB as Idempotency Store
    participant S as Service

    C->>API: Request key=K
    API->>DB: Lookup K
    alt Key chưa tồn tại
        DB-->>API: MISS
        API->>DB: Reserve K + request hash
        API->>S: Process
        S-->>API: Result
        API->>DB: Save result
        API-->>C: Result
    else Key tồn tại cùng request hash
        DB-->>API: Saved/in-progress result
        API-->>C: Replay same result/status
    else Key tồn tại nhưng payload khác
        DB-->>API: Conflict
        API-->>C: 409 IDEMPOTENCY_KEY_REUSED
    end
```

---

# 39. Internal Events

| Event | Producer | Consumer ví dụ |
|---|---|---|
| `TapAccepted` | Transit | Journey, History |
| `JourneyCompleted` | Transit | Fare, Reporting |
| `FareCalculated` | Fare | Aggregation, Finance |
| `AggregationReadyToCollect` | Transit | Payment |
| `PaymentAuthorized` | Payment | Transit, History |
| `PaymentDeclined` | Payment | Debt, Deny List |
| `PaymentUnknown` | Payment | Inquiry Worker, Operations |
| `DebtRecovered` | Debt | Deny List, Finance |
| `DenyListChanged` | Risk/Debt | Device Distribution |
| `ReconciliationCompleted` | Finance | Reporting, Operations |
| `DeviceVersionChanged` | Device | Monitoring/Audit |

Mẫu event envelope:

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

# 40. Database Schema tối thiểu

```text
merchant
service
acquiring_profile
merchant_mid
terminal
routing_profile
routing_route
risk_profile
risk_rule
fare_policy
station
route_line
journey
tap_event
aggregation_cycle
payment_instrument_ref
payment_order
payment_attempt
provider_message
debt
debt_recovery_attempt
deny_list_entry
frr_sll_claim
ledger_entry
reconciliation_batch
reconciliation_item
settlement_record
device
device_deployment
device_heartbeat
audit_event
```

## 40.1. Index quan trọng

- `tap_event(device_id, device_sequence)` unique;
- `tap_event(payment_account_ref, event_time)`;
- `journey(payment_account_ref, state, opened_at)`;
- `aggregation(payment_account_ref, state, started_at)`;
- `payment_order(idempotency_key, tenant_id)` unique;
- `payment_attempt(provider, provider_transaction_id)` unique;
- `deny_list_entry(payment_account_ref, status)`;
- `debt(state, next_attempt_at)`;
- `device_heartbeat(device_id, received_at)`.

---

# 41. Error Model

| Code | Ý nghĩa | Hành vi |
|---|---|---|
| `TAP_INVALID_SIGNATURE` | Chữ ký device sai | Reject + security alert |
| `TAP_REPLAY_DETECTED` | sequence/nonce đã dùng | Reject |
| `DENY_LISTED` | Payment account đang bị chặn | Không mở gate |
| `JOURNEY_ALREADY_OPEN` | Có journey active bất thường | Áp policy/manual handling |
| `JOURNEY_NOT_FOUND` | Tap-out không tìm thấy tap-in | Default fare/exception |
| `FARE_POLICY_UNAVAILABLE` | Không có fare version hiệu lực | Fail-safe policy |
| `NO_ELIGIBLE_ROUTE` | Không có MID/gateway phù hợp | Reject/defer theo policy |
| `PROVIDER_TIMEOUT_UNKNOWN` | Chưa biết provider đã xử lý chưa | Inquiry, không retry mù |
| `PAYMENT_DECLINED` | Business decline | Debt/deny classification |
| `SETTLEMENT_UNMATCHED` | Đối soát không khớp | Exception queue |
| `TENANT_ACCESS_DENIED` | Cross-merchant access | 403/404 + audit |

---

# 42. Security Checklist cho đội code

## 42.1. API và identity

- OAuth2/OIDC cho portal/user;
- mTLS/device certificate cho terminal;
- RBAC + merchant/tenant scope;
- MFA cho admin;
- maker-checker cho routing, fare, refund và credential;
- signed webhook, timestamp, nonce và replay protection;
- rate limit theo tenant/device.

## 42.2. Data

- Không log PAN/CVV/track/PIN/cryptogram;
- Field-level encryption cho dữ liệu nhạy cảm;
- Token merchant-scoped;
- Tách Identity, Transit và Payment domain bằng internal ID;
- Retention policy cho travel history và payment log;
- Immutable audit trail.

## 42.3. Secret/key

- Vault/KMS/HSM;
- Rotation;
- Dual control/split knowledge cho key ceremony;
- Secret không xuất hiện trên UI sau khi lưu;
- Production access theo JIT và audit.

---

# 43. Observability và SLO

## 43.1. Metrics quan trọng

- Tap decision latency p50/p95/p99;
- Gate open decision success rate;
- Device online/offline count;
- Authorization success rate theo provider/BIN/scheme;
- Provider timeout và UNKNOWN rate;
- Aggregation close backlog;
- Debt outstanding và recovery rate;
- Deny-list distribution lag;
- Reconciliation mismatch count/value;
- Settlement pending age;
- Duplicate/replay detection;
- Config rollout success.

## 43.2. Trace correlation

Mọi log/event cần các ID:

```text
trace_id
request_id
correlation_id
merchant_id
service_id
terminal_id
journey_id
aggregation_id
payment_order_id
payment_attempt_id
provider_transaction_id
```

Không đưa payment credential vào trace baggage.

---

# 44. Test Strategy

## 44.1. Unit test

- Fare calculation;
- Journey matching;
- Routing strategy;
- Risk rule;
- Response-code classification;
- State transition;
- Retry schedule;
- Reconciliation matching.

## 44.2. Integration test

- MPGS sandbox;
- NAPAS/acquirer simulator;
- Callback/webhook duplicate/out-of-order;
- Timeout + inquiry + reversal;
- File reconciliation;
- Device mTLS và signed message;
- List/profile version distribution.

## 44.3. End-to-end scenarios tối thiểu

1. Tap-in/tap-out và capture thành công;
2. First tap authorization declined;
3. Deferred entry accepted, authorization sau đó decline;
4. Missing tap-out;
5. Multiple journey aggregation;
6. Capture timeout nhưng inquiry xác nhận success;
7. Debt recovery success và deny-list removal;
8. Debt recovery retryable decline;
9. FRR/SLL eligible;
10. Technical decline không đưa vào deny list;
11. Terminal offline upload lại;
12. Duplicate tap/message replay;
13. Cross-tenant access attempt;
14. Reconciliation internal-only/provider-only mismatch;
15. Config version rollback.

## 44.4. Performance/field test

- Peak tap rate tại giờ cao điểm;
- Gate decision p99;
- Mất kết nối concentrator;
- 10.000+ terminal tải list cùng lúc;
- Broker/DB failover;
- Clock drift;
- Certificate rotation;
- Large settlement files.

---

# 45. Backlog triển khai rút ra từ trang 188-194

## 45.1. Fare Management

- Transit client account;
- Deny/Debt/FRR/Zero-debt list;
- Debt recovery API/function;
- Automated debt recovery;
- Passenger debt channels;
- Travel history ít nhất theo yêu cầu tài liệu;
- Inspector validation;
- Fare API collection;
- Fare pricing/configuration;
- Transit model payment processing.

## 45.2. Transaction Processing

- Thu thập tap/EMV transaction data;
- PCI-compliant storage/retention;
- Internal và MPGS APIs;
- Aggregation và risk;
- Encrypt/decrypt;
- Card Data Vault integration;
- ATC/scheme-specific controls.

## 45.3. Terminal/Device

- Payment service;
- QR payment;
- Device status;
- Device Management module;
- App/profile/list deployment;
- Terminal certification.

## 45.4. Certification

```mermaid
flowchart LR
    A[Chốt acquirer/pricing/onboarding] --> B[Ký hợp đồng merchant]
    B --> C[Tạo MSO/project/test merchant]
    C --> D[Chuẩn bị terminal + L2/L3/EMV]
    D --> E[API & transaction testing]
    E --> F[DCF/clearing/reconciliation testing]
    F --> G[Terminal certification]
    G --> H[Sign-off]
    H --> I[Pilot]
    I --> J[Production migration]
```

---

# 46. Lộ trình phát triển đề xuất

```mermaid
flowchart LR
    P0[Phase 0<br/>Discovery & Compliance]
    P1[Phase 1<br/>Tap/Journey/Fare Core]
    P2[Phase 2<br/>One Provider Payment]
    P3[Phase 3<br/>Aggregation & Debt]
    P4[Phase 4<br/>Multi-provider Routing]
    P5[Phase 5<br/>Certification & Pilot]
    P6[Phase 6<br/>Finance/Scale/Optimization]

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

| Phase | Deliverable |
|---|---|
| 0 | BRD/SRS, money flow, data flow, PCI scope, scheme/acquirer confirmation |
| 1 | Device identity, tap ledger, journey, fare policy, ops dashboard |
| 2 | Token/reference model, payment order/attempt, MPGS connector, reconciliation cơ bản |
| 3 | PAYG/MTT aggregation, deny list, debt recovery, passenger support |
| 4 | Multi-MID/multi-gateway routing, health, fee, risk controls |
| 5 | EMV/terminal/provider certification, field pilot |
| 6 | Full settlement, revenue allocation, DWH, fraud optimization, DR/HA |

---

# 47. Những câu hỏi bắt buộc phải chốt với khách hàng

## 47.1. Business và pháp lý

1. Merchant of Record là ai?
2. Ai sở hữu MID và tài khoản nhận settlement?
3. Ai chịu chargeback, unpaid fare và FRR/SLL loss?
4. Payment Hub có giữ/chuyển tiền hay chỉ orchestration?
5. Ai xuất hóa đơn?
6. Revenue partition giữa nhiều operator thế nào?

## 47.2. Fare/journey

1. Flat/distance/time/zone fare?
2. Missing tap-in/tap-out xử lý thế nào?
3. Maximum journey duration?
4. Transfer, daily cap, weekly cap?
5. Khi fare config không khả dụng, gate fail-open hay fail-close?
6. Có anonymous passenger hay cần KYC account?

## 47.3. Payment

1. Acquirer/gateway nào hỗ trợ transit transaction context?
2. Nominal amount, aggregation limit/period là bao nhiêu?
3. Verify/authorize/capture sequence chính thức cho từng scheme?
4. Response-code mapping recoverable/unrecoverable/not-claimable?
5. Retry count/window?
6. FRR/SLL claim rule và evidence?
7. Callback/inquiry/reversal support?

## 47.4. Device

1. Gate latency target?
2. Offline duration tối đa?
3. Device OS, secure element, SAM/HSM model?
4. MDM vendor và update protocol?
5. Clock synchronization?
6. Full/delta deny-list size và SLA phân phối?

## 47.5. NFR

1. TPS giờ cao điểm;
2. Số ga/gate/validator;
3. Availability/RTO/RPO;
4. Data retention;
5. PCI DSS scope/certification owner;
6. Monitoring, SOC và incident response;
7. DR test và scheme certification timeline.

---

# 48. Kết luận dành cho lập trình viên

Khi nhìn toàn bộ tài liệu, không nên nghĩ đây chỉ là “API thanh toán”. Đây là tổ hợp của bốn hệ thống:

1. **Transit engine:** tap, journey, fare và aggregation;
2. **Payment orchestrator:** routing, risk, authorize/capture và connector;
3. **Debt and operational engine:** deny list, recovery, FRR/SLL, support;
4. **Financial platform:** history, reconciliation, settlement và reporting.

Luồng quan trọng nhất cần giữ đúng là:

```text
Tap -> Local Eligibility -> Journey -> Fare/Aggregation
-> Risk -> Payment -> Canonical State -> Debt/Deny nếu thất bại
-> Reconciliation -> Settlement -> Reporting
```

Ba nguyên tắc kỹ thuật quyết định thành bại:

- **Không double charge:** idempotency, UNKNOWN state, inquiry và reconciliation;
- **Không làm gate chậm:** tách luồng real-time khỏi hậu xử lý;
- **Không làm rộng PCI scope:** token hóa, CDE isolation, HSM/KMS và log masking.

---

# PHỤ LỤC A - MẪU CẤU TRÚC SOURCE CODE

```text
payment-hub/
├── apps/
│   ├── public-api/
│   ├── device-gateway/
│   ├── merchant-portal-api/
│   └── workers/
├── modules/
│   ├── merchant-config/
│   ├── identity-access/
│   ├── transit-journey/
│   ├── fare-engine/
│   ├── transaction-orchestration/
│   ├── risk-engine/
│   ├── payment-connectors/
│   │   ├── mpgs/
│   │   ├── napas/
│   │   └── acquirer-x/
│   ├── debt-recovery/
│   ├── deny-list/
│   ├── device-management/
│   ├── reconciliation/
│   └── reporting/
├── shared/
│   ├── canonical-model/
│   ├── security/
│   ├── observability/
│   └── testing-fixtures/
├── infrastructure/
│   ├── database/
│   ├── messaging/
│   ├── secrets/
│   └── deployment/
└── docs/
    ├── adr/
    ├── api/
    ├── data-model/
    └── runbooks/
```

---

# PHỤ LỤC B - CHECKLIST CODE REVIEW PAYMENT

- [ ] Endpoint có idempotency không?
- [ ] State transition có hợp lệ và atomic không?
- [ ] Timeout có đi vào UNKNOWN thay vì FAILED ngay không?
- [ ] Retry có thể tạo duplicate charge không?
- [ ] Có lưu PAN/CVV/EMV sensitive data trong log không?
- [ ] Tenant scope lấy từ token hay tin client truyền lên?
- [ ] Provider response code có được normalize nhưng vẫn giữ raw code để tra soát không?
- [ ] Config/rule version có được ghi vào transaction không?
- [ ] Event có correlation/causation ID không?
- [ ] Callback out-of-order và duplicate đã test chưa?
- [ ] Reconciliation có thể sửa state sai do online flow không?
- [ ] Audit có ghi người thay đổi routing/fare/refund không?
- [ ] Terminal message có signature, sequence và anti-replay không?
- [ ] Sensitive field có retention/deletion policy không?

---


# PHỤ LỤC C - CHỈ MỤC CHI TIẾT 195 TRANG CỦA PDF

| Trang | Nội dung |
|---:|---|
| 1 | Bìa Merchant Management System |
| 2-5 | Mô hình 4 bên, stakeholder và Authorization/Clearing/Settlement |
| 6 | Mục lục transaction flow |
| 7 | Contactless POS qua acquiring host |
| 8 | E-commerce flow qua MPGS/NAPAS/card schemes |
| 9 | Contactless POS qua MPGS |
| 10 | Vai trò TECH/BIZ/OPS của MPMS |
| 11 | Mục lục functional modules |
| 12 | Sơ đồ 9 module MPMS |
| 13 | Sơ đồ tích hợp giữa module và external gateway |
| 14 | Mục lục Merchant Management |
| 15 | Tổng quan MST, Account, Loyalty/Promotion |
| 16 | Merchant/Service/Routing profile chi tiết |
| 17 | Account Management chi tiết |
| 18 | Loyalty & Promotion chi tiết |
| 19 | Mục lục Transaction Management |
| 20 | Tổng quan Transaction/Risk/Payment Processing |
| 21 | Tích hợp Transaction Management với Merchant và Operation |
| 22 | Mục lục Operation Management |
| 23 | Financial/Historical/Reporting overview |
| 24 | Tích hợp Operation modules |
| 25 | Mục lục transaction processing functions |
| 26 | Khái niệm processing/risk/routing/gateway |
| 27 | 15 nhóm configuration & sync |
| 28 | End-to-end transaction through MPMS |
| 29 | Routing scenarios theo gateway/MID/acquirer |
| 30 | Risk rules: list và velocity |
| 31 | API/ISO gateway, KMS, token/card vault |
| 32 | Accounting, reconciliation, loyalty/promotion finance |
| 33 | Merchant/client interface |
| 34 | Mục lục MPGS e-commerce |
| 35 | Hosted Checkout/Hosted Session/Direct Payment |
| 36 | API và transaction type support |
| 37-38 | Sample 3DS authentication và verify card |
| 39 | MPGS implementation tasks |
| 40 | Mục lục AFC |
| 41 | AFC 5-layer concept |
| 42 | Layer 1 fare media |
| 43 | Layer 2-3 thiết bị và concentrator |
| 44 | Layer 4-5 back office và clearing house |
| 45 | Mapping MPMS với AFC |
| 46 | Mục lục MPMS transit development |
| 47 | Kiến trúc mở rộng Fare/Device Management |
| 48 | Fare configuration, ticket payment, lists |
| 49 | Device management/monitoring |
| 50 | Terminal app/payment/QR/GPS/station tracking |
| 51 | Additional transit API sequence |
| 52 | Mục lục open-loop transit model |
| 53 | Open-loop payment flow with EMV cards |
| 54 | Mastercard Retail-like vs Visa KFT |
| 55 | MC Retail-like Bus real-time/deferred overview |
| 56 | Visa KFT Bus deferred overview |
| 57 | MC PAYG vs Visa MTT |
| 58 | MC PAYG Bus |
| 59 | Visa MTT Bus |
| 60 | MC PAYG Metro |
| 61 | Visa MTT Metro |
| 62 | Mục lục debt recovery/FRR/SLL |
| 63 | Tổng quan debt lifecycle |
| 64 | Debt collection channels |
| 65 | FRR/SLL concept |
| 66 | Mục lục Mastercard Bus |
| 67 | Mastercard Bus implementation scope |
| 68-72 | Retail-like real-time authorization, success/fail/highlights |
| 73-77 | Retail-like deferred authorization, success/fail/highlights |
| 78-83 | PAYG sequence và API highlights |
| 84-89 | Merchant Initiated Debt Recovery và response-code classification |
| 90-92 | First Ride Risk sequence và API highlights |
| 93-98 | Zero Debt Recovery qua acquirer call center |
| 99 | Mục lục Visa Bus |
| 100 | Visa Bus implementation scope |
| 101-105 | KFT real-time authorization |
| 106-110 | KFT deferred authorization |
| 111-117 | Visa MTT Bus |
| 118-122 | Visa Merchant Initiated Debt Recovery |
| 123-125 | Shared Liability Limit |
| 126-131 | Visa Zero Debt Recovery |
| 132 | Mục lục Mastercard Metro |
| 133 | Mastercard Metro scope |
| 134-142 | PAYG Metro sequences và highlights |
| 143-148 | MIDR Metro |
| 149-151 | FRR Metro |
| 152-158 | Zero Debt Recovery Metro |
| 159 | Mục lục Visa Metro |
| 160 | Visa Metro scope |
| 161-170 | Visa MTT Metro sequences và highlights |
| 171-176 | Visa Metro MIDR |
| 177-179 | First Ride/Shared Liability flow |
| 180-186 | Visa Metro Zero Debt Recovery |
| 187 | Mục lục implementation Metro |
| 188-190 | Fare Management backlog và operational requirements |
| 191-192 | Transaction Processing backlog và PCI/aggregation requirements |
| 193 | Terminal App & Device Management backlog |
| 194 | Transit certification tasks |
| 195 | Biometric placeholder |

---

# PHỤ LỤC D - KẾT LUẬN TỪ TÀI LIỆU GỐC CHO PAYMENT HUB METRO

Từ tài liệu này, Payment Hub Metro nên được định nghĩa là một **Transit Payment Orchestration & Operations Platform**, tối thiểu gồm các capability:

1. Merchant/Operator/Service/MID/TID management;
2. Multi-acquirer/multi-gateway routing;
3. Risk rule và deny-list distribution;
4. EMV transit transaction processing;
5. Fare/journey/aggregation management;
6. Mastercard PAYG và Visa MTT/KFT adapters;
7. Debt recovery, FRR/SLL và zero debt recovery;
8. Token/PAR/PAN hash/card vault;
9. KMS/HSM integration;
10. Terminal/MDM integration;
11. Reconciliation, settlement và revenue partitioning;
12. Merchant/operator/client/inspector portals;
13. Audit, monitoring, alerting và certification evidence.

**Bước tiếp theo hợp lý:** chuyển tài liệu thành bộ deliverable gồm `BRD -> Domain Model -> State Machine -> API Specification -> Logical Architecture -> Security Architecture -> NFR/Sizing -> Certification & Rollout Plan`.
