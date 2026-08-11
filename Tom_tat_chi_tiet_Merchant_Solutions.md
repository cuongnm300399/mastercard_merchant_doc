# MERCHANT SOLUTIONS / MPMS / OPEN-LOOP TRANSIT PAYMENT
## Bản đọc hiểu, tóm tắt và chỉ mục chi tiết tài liệu khách hàng

> **Nguồn:** `Merchant solutions.pdf` - 195 trang, được xây dựng từ bản PowerPoint “MERCHANT SOLUTIONS”.  
> **Phạm vi tài liệu:** Merchant Payment Management System (MPMS), Mastercard Payment Gateway Services (MPGS), NAPAS, Automated Fare Collection (AFC), thanh toán open-loop cho xe buýt/metro, debt recovery, First Ride Risk/Shared Liability Limit và kế hoạch triển khai.

---

## 0. Cách đọc tài liệu này

Tài liệu gốc có cấu trúc khá logic nhưng dài và lặp lại nhiều sequence flow giữa Mastercard/Visa, bus/metro. Bản tóm tắt này được tổ chức theo 4 lớp để dễ đọc:

1. **Nắm bức tranh tổng thể:** đọc mục 1, 2, 3 và 5.
2. **Hiểu kiến trúc hệ thống:** đọc mục 4 từ Chương 3 đến Chương 10, sau đó mục 5.
3. **Hiểu nghiệp vụ thanh toán transit:** đọc mục 4 từ Chương 11 đến Chương 16, sau đó mục 6 và 7.
4. **Chuẩn bị triển khai:** đọc mục 10, 11 và 12.

### Lộ trình đọc nhanh theo vai trò

| Vai trò | Nên đọc trước | Mục tiêu |
|---|---:|---|
| Ban lãnh đạo/Product Owner | Trang 1-10, 40-45, 187-194 | Hiểu business model, phạm vi AFC và khối lượng triển khai |
| Solution/Enterprise Architect | Trang 11-33, 41-51, 187-193 | Hiểu module, tích hợp, dữ liệu và ranh giới hệ thống |
| Payment Engineer | Trang 25-39, 52-186 | Hiểu routing, risk, MPGS API và các transaction flow |
| Transit/AFC Engineer | Trang 40-65, 132-186 | Hiểu fare, terminal, tap-in/tap-out và aggregation |
| Risk/Fraud/Operations | Trang 29-32, 62-65, 84-98, 118-131, 143-158, 171-186 | Hiểu deny list, debt recovery, FRR/SLL và đối soát |
| PM/Delivery Manager | Trang 39, 187-194 | Hiểu onboarding, certification, pilot và production migration |

---

# 1. Tóm tắt điều hành

## 1.1. Luận điểm chính của tài liệu

Tài liệu đề xuất xây dựng **Merchant Payment Management System - MPMS** như một lớp điều phối trung tâm nằm giữa:

- Các kênh bán hàng và thiết bị: website, mobile app, POS/validator, service desk, inspector device;
- Hệ thống nghiệp vụ merchant/transit: merchant profile, dịch vụ, fare, hành trình, loyalty, tài khoản khách hàng;
- Hạ tầng thanh toán: MPGS, NAPAS, acquirer, ví điện tử và các card scheme;
- Vận hành tài chính: lịch sử giao dịch, hóa đơn, đối soát, settlement, báo cáo và phân chia doanh thu.

MPMS không chỉ là một payment gateway đơn thuần. Nó đồng thời thực hiện 4 vai trò:

1. **Payment orchestration:** nhận giao dịch, kiểm tra tham số, chọn gateway/MID, routing và theo dõi trạng thái.
2. **Merchant & service management:** quản lý merchant, service provider, MID, TID, MCC, người dùng và quyền truy cập.
3. **Risk & financial operations:** kiểm soát fraud/risk, đối soát, settlement, invoice, fee và báo cáo.
4. **Transit extension:** quản lý fare, hành trình, thiết bị, deny list, debt recovery, aggregation và các mô hình thanh toán open-loop.

## 1.2. Kiến trúc chức năng cốt lõi

Tài liệu chia MPMS thành ba nhóm module nền tảng và hai module mở rộng cho transit:

### A. Merchant Management Modules

- Merchant/Service/Terminal Management;
- Account Management;
- Loyalty & Promotion.

### B. Transaction Management Modules

- Transaction Processing;
- Risk Management;
- Payment Processing.

### C. Operation Management Modules

- Financial Processing;
- Historical Transaction;
- Reporting.

### D. Transit Extension

- Fare Management;
- Device Management;
- Terminal applications và transit APIs.

## 1.3. Các mô hình thanh toán transit được trình bày

Tài liệu phân tích các mô hình chính sau:

- **Mastercard Retail-Like Acceptance:** giao dịch như bán lẻ, có thể authorization real-time hoặc deferred authorization.
- **Visa Known Fare Transaction - KFT:** áp dụng khi giá vé đã biết tại thời điểm giao dịch.
- **Mastercard Pay As You Go - PAYG:** thực hiện authorization số tiền danh nghĩa, cộng gộp nhiều chuyến và capture tổng tiền.
- **Visa Mobility & Transport Transaction - MTT:** xác minh thẻ, cộng gộp hành trình và thực hiện authorization/capture tổng hợp.
- **Merchant Initiated Debt Recovery - MIDR:** merchant chủ động thu hồi khoản nợ sau giao dịch bị từ chối.
- **First Ride Risk - FRR / Shared Liability Limit - SLL:** cơ chế chia sẻ rủi ro cho chuyến đầu khi authorization không thành công.
- **Zero Debt Recovery:** kiểm tra hoặc giải phóng deny list bằng giao dịch thu hồi nợ và reversal/void phù hợp.

## 1.4. Kết luận quan trọng nhất

Tài liệu thực chất là một **solution concept + functional blueprint + scheme flow handbook**, chưa phải BRD/SRS hoàn chỉnh. Nó đủ tốt để:

- Xác định phạm vi hệ thống;
- Chia module;
- Nhận diện luồng nghiệp vụ và tích hợp;
- Lập backlog sơ bộ;
- Trao đổi với acquirer, Mastercard/MPGS, NAPAS và nhà cung cấp thiết bị.

Tuy nhiên, trước khi phát triển cần chuyển hóa thành:

- Business rules chính thức;
- API contract;
- Data model;
- State machine;
- NFR/SLA;
- Security architecture;
- Certification plan;
- RACI và kế hoạch triển khai có timeline.

---

# 2. Bản đồ tổng thể 18 chương của tài liệu gốc

| Chương | Trang | Chủ đề | Kết quả cần nắm |
|---:|---:|---|---|
| 1 | 1-5 | Mô hình thanh toán thẻ 4 bên | Merchant, Acquirer, Issuer, Cardholder; authorization-clearing-settlement |
| 2 | 6-10 | Luồng thanh toán và vai trò MPMS | POS, e-commerce, MPGS, NAPAS và giá trị của MPMS |
| 3 | 11-13 | Tổng quan module MPMS | 9 module và luồng tích hợp nội bộ/đối tác |
| 4 | 14-18 | Merchant Management | Merchant/service/terminal, account, loyalty/promotion |
| 5 | 19-21 | Transaction Management | Processing, risk, payment connector/key/token |
| 6 | 22-24 | Operation Management | Accounting, reconciliation, settlement, history, reporting |
| 7 | 25-33 | Transaction Processing Functions | Routing, risk rule, vault/KMS, tài chính, giao diện |
| 8 | 34-39 | MPGS e-commerce | Hosted Checkout, Hosted Session, Direct Payment, 3DS và onboarding |
| 9 | 40-45 | AFC 5 lớp | Fare media, thiết bị, concentrator, back office, clearing house |
| 10 | 46-51 | Phát triển MPMS cho transit | Fare, device, terminal app, API tap-in/tap-out/debt recovery |
| 11 | 52-61 | Tổng quan open-loop transit qua MPGS | So sánh Mastercard/Visa, bus/metro, PAYG/MTT/KFT |
| 12 | 62-65 | Debt Recovery, FRR, SLL | Các kênh thu hồi nợ và chia sẻ rủi ro |
| 13 | 66-98 | Mastercard Bus | Retail-like, deferred, PAYG, MIDR, FRR, zero debt recovery |
| 14 | 99-131 | Visa Bus | KFT, MTT, MIDR, SLL, zero debt recovery |
| 15 | 132-158 | Mastercard Metro | PAYG, aggregation, MIDR, FRR, zero debt recovery |
| 16 | 159-186 | Visa Metro | MTT, aggregation, MIDR, SLL/FRR, zero debt recovery |
| 17 | 187-194 | Kế hoạch triển khai Metro | Backlog fare/transaction/device và terminal certification |
| 18 | 195 | Biometric for Transit | Placeholder, chưa có nội dung |

---

# 3. Thuật ngữ và ký hiệu cần biết

| Thuật ngữ | Ý nghĩa trong tài liệu |
|---|---|
| **MPMS** | Merchant Payment Management System - lớp quản lý merchant, điều phối giao dịch và vận hành tài chính |
| **MPGS** | Mastercard Payment Gateway Services - payment gateway của Mastercard |
| **AFC** | Automated Fare Collection - hệ thống thu vé tự động cho giao thông công cộng |
| **Acquirer** | Ngân hàng/tổ chức chấp nhận thanh toán, ký hợp đồng với merchant |
| **Issuer** | Ngân hàng/tổ chức phát hành thẻ cho cardholder |
| **Card Scheme** | Mạng thẻ như Mastercard, Visa, JCB; định tuyến, rule và clearing/settlement |
| **Authorization** | Xin issuer phê duyệt giao dịch hoặc giữ hạn mức |
| **Clearing** | Trao đổi dữ liệu giao dịch và xác định nghĩa vụ phải trả |
| **Settlement** | Chuyển tiền ròng sau clearing |
| **MID** | Merchant ID do acquirer/gateway cấp cho merchant |
| **TID** | Terminal ID của POS/validator/thiết bị |
| **MCC** | Merchant Category Code; tài liệu yêu cầu Service ID và MID dùng chung MCC khi routing |
| **MSO** | Merchant/Service Organization hoặc cấu hình tổ chức merchant trên MPGS theo ngữ cảnh tài liệu |
| **DCF** | File clearing/settlement được trao đổi giữa MPGS và acquirer |
| **3DS** | 3-D Secure - xác thực cardholder trong e-commerce |
| **ACS** | Access Control Server của issuer phục vụ 3DS challenge/frictionless |
| **PAN/FPAN** | Số thẻ gốc; là dữ liệu nhạy cảm thuộc phạm vi PCI DSS |
| **PAR** | Payment Account Reference - định danh ổn định của tài khoản thanh toán, hữu ích để liên kết token/PAN |
| **Token Vault/Card Data Vault** | Kho lưu token, PAN mã hóa, PAN hash, masked PAN, PAR và wallet reference |
| **KMS** | Key Management System - quản lý khóa giao tiếp, mã hóa và PAN hash |
| **EMV Contactless** | Chuẩn giao dịch thẻ chip không tiếp xúc |
| **CDA** | Combined Dynamic Data Authentication - kiểm tra xác thực offline của thẻ EMV |
| **PAYG** | Pay As You Go - cộng gộp nhiều chuyến rồi thu tổng tiền |
| **KFT** | Known Fare Transaction - giá vé đã biết tại thời điểm giao dịch |
| **MTT** | Mobility & Transport Transaction - mô hình Visa cho giao dịch mobility/transit |
| **Retail-Like** | Giao dịch transit được xử lý gần giống giao dịch bán lẻ |
| **Deferred Authorization** | Cho phép hành khách đi sau kiểm tra offline, gửi authorization lên issuer sau |
| **Aggregation** | Gom nhiều tap/chuyến thành một chu kỳ và thu tổng số tiền |
| **MIDR** | Merchant Initiated Debt Recovery - merchant chủ động gửi giao dịch thu hồi nợ |
| **FRR** | First Ride Risk - cơ chế Mastercard chia sẻ rủi ro chuyến đầu |
| **SLL** | Shared Liability Limit - khái niệm chia sẻ trách nhiệm/rủi ro trong flow Visa của tài liệu |
| **Deny List** | Danh sách thẻ/tài khoản không được tiếp tục sử dụng tại terminal |
| **Zero Debt Recovery** | Quy trình xác minh/giải phóng thẻ khỏi deny list, có thể đi kèm void/reversal |
| **ATC** | Application Transaction Counter của thẻ EMV |
| **CP/CNP** | Card Present/Card Not Present |
| **PCI DSS** | Chuẩn bảo mật dữ liệu ngành thẻ |

> **Lưu ý thuật ngữ:** Tài liệu có một số lỗi chính tả và không nhất quán, ví dụ “Know Fare”/“Known Fare”, “KFT”/“MTT”, “Retail Like”, “First Ride Risk” và “Shared Liability Limit”. Khi chuyển sang BRD/SRS phải chuẩn hóa glossary và tên API/state.

---

# 4. Tóm tắt chi tiết theo từng chương

## Chương 1 - Mô hình thanh toán thẻ 4 bên (trang 1-5)

### Mục tiêu

Giải thích hệ sinh thái thanh toán thẻ và ba giai đoạn cơ bản của một giao dịch.

### Nội dung chính

- **Merchant:** cung cấp hàng hóa/dịch vụ, có POS hoặc kênh online, tích hợp payment gateway và thực hiện đối soát với acquirer.
- **Acquirer:** ký hợp đồng với merchant, cấp MID/TID, tiếp nhận và xử lý giao dịch chấp nhận thanh toán.
- **Issuer:** phát hành thẻ/tài khoản, kiểm tra số dư/hạn mức và quyết định chấp thuận hay từ chối.
- **Cardholder:** người sử dụng thẻ để mua hàng/dịch vụ.
- **Payment Network:** kết nối acquirer-issuer trong nước/quốc tế, thiết lập rule, routing và settlement.

Ba bước giao dịch:

1. **Authorization:** issuer phê duyệt giao dịch.
2. **Clearing:** issuer và acquirer trao đổi record để xác định nghĩa vụ tài chính.
3. **Settlement:** chuyển tiền ròng thực tế.

### Điểm cần nhớ

Authorization thành công không đồng nghĩa tiền đã settlement. Thiết kế MPMS phải duy trì vòng đời giao dịch xuyên suốt từ request, authorization, capture, clearing, reconciliation đến settlement.

### Chỉ mục trang

- Trang 1: Bìa.
- Trang 2: Danh sách 4 bên.
- Trang 3: Sơ đồ 4-party model.
- Trang 4: Authorization/Clearing/Settlement.
- Trang 5: Vai trò từng stakeholder.

---

## Chương 2 - Luồng thanh toán và vai trò MPMS (trang 6-10)

### Các luồng được trình bày

1. **Contactless POS qua Acquiring Host:** merchant/merchant management gửi authorization đến acquirer, sau đó đi NAPAS hoặc card scheme; clearing và settlement xử lý theo tuyến nội địa/quốc tế.
2. **E-commerce qua MPGS:** website/app -> merchant management -> MPGS -> Mastercard/Visa/JCB/NAPAS/acquirer/issuer.
3. **Contactless POS qua MPGS:** terminal đi qua MPMS/MPGS thay vì chỉ qua acquiring host.

### Vai trò của MPMS

#### Về công nghệ

- Mở rộng nhiều kênh thanh toán;
- Chuẩn bị sẵn kiến trúc để tích hợp phương thức thanh toán mới;
- Tập trung hóa cấu hình và quản lý thanh toán;
- Chuẩn hóa integration cho website, app, POS và đối tác.

#### Về kinh doanh

- Tăng tỷ lệ chấp nhận và khả năng tiếp cận khách hàng;
- Quản lý risk/fraud;
- Xây loyalty/promotion dựa trên hành vi thanh toán;
- Tối ưu phí theo gateway/acquirer/MID.

#### Về vận hành

- Kết nối invoice issuer và các nhà cung cấp;
- Quản lý processing cost;
- Tùy biến dashboard/report cho quản trị.

### Chỉ mục trang

- Trang 6: Mục lục chương.
- Trang 7: Contactless POS qua acquiring host.
- Trang 8: E-commerce transaction flow.
- Trang 9: Contactless POS qua MPGS.
- Trang 10: Vai trò TECH/BIZ/OPS của MPMS.

---

## Chương 3 - Tổng quan kiến trúc module MPMS (trang 11-13)

### Kiến trúc tổng thể

Kênh vào gồm partner system, website, application và terminal. Các kênh kết nối qua:

- Partner Integration Server;
- Web Server;
- App Server;
- MDM Server.

Sau đó dữ liệu đi vào ba domain module:

1. Merchant Management;
2. Transaction Management;
3. Operation Management.

Ngoài hệ thống là MPGS, NAPAS, acquirer và e-wallet.

### Luồng tích hợp

- **Payment request/response:** đi theo trục Transaction Processing -> Risk -> Payment Processing.
- **Internal integration:** đồng bộ merchant/service/MID/TID, account, loyalty, transaction history, financial và reporting.
- **Portal:** merchant, service provider và client truy cập qua web/app server.

### Kết luận kiến trúc

MPMS là một **orchestration platform có nhiều bounded context**, không nên triển khai thành một khối monolith duy nhất nếu kỳ vọng mở rộng nhiều acquirer, nhiều terminal và nhiều operator transit.

---

## Chương 4 - Merchant Management Modules (trang 14-18)

### 4.1. MST Management - Merchant/Service/Transaction Processing

Quản lý ba profile chính:

#### Merchant Profile

- Merchant name;
- Acquirer bank;
- Contract ID;
- Pricing;
- MCC và mô tả;
- MID;
- Payment gateway: MPGS/NAPAS;
- Card scheme và currency;
- Integration model;
- 3DS configuration;
- Transaction types: authorize, capture, purchase/pay, void, refund, verify, tokenize;
- Recurring, card-present, unique reference/order;
- Token pool;
- TID và vị trí terminal.

#### Service Provider Profile

- Service ID;
- Tên nhà cung cấp;
- Hợp đồng;
- MCC;
- Pricing/commission;
- Địa chỉ, website và thông tin liên hệ.

#### Transaction Routing Profile

- Routing ID/name;
- Một hoặc nhiều Service ID;
- Nhiều MID;
- Round Robin hoặc First-in-list/priority;
- Enable/disable risk management;
- Ràng buộc Service ID và MID phải cùng MCC.

### 4.2. Account Management

Ba nhóm tài khoản:

- **Merchant Internal User:** admin/operator, quyền cấu hình hoặc chỉ xem theo module;
- **Service Provider User:** admin/operator, dashboard dịch vụ;
- **Client User:** profile/KYC, password/passkey/biometric, card/wallet, lịch sử thanh toán và loyalty balance.

### 4.3. Loyalty & Promotion

- Loyalty program: kỳ hiệu lực, nhóm khách hàng, earn rate, round up/down, điều kiện tích điểm, burn rate;
- Promotion campaign: thời gian, rule theo card/wallet, nguồn funding;
- Processing profile: chọn service áp dụng và thứ tự xử lý loyalty/promotion;
- Scheduler để kích hoạt chương trình.

### Điểm kiến trúc cần lưu ý

- Merchant, Service Provider, MID, TID, MCC và Routing Profile là master data quan trọng.
- Thay đổi profile phải version hóa và audit.
- Không nên dùng trực tiếp thông tin merchant trong code routing; nên qua một cấu hình được publish/cache.

---

## Chương 5 - Transaction Management Modules (trang 19-21)

### 5.1. Transaction Processing Module

- Tiếp nhận giao dịch từ merchant/channel;
- Xác thực Service ID/MID;
- Chọn transaction processing profile;
- Chọn gateway và MID;
- Thực hiện routing theo Round Robin hoặc priority/threshold;
- Đồng bộ trạng thái sang history/financial/reporting.

### 5.2. Risk Management Module

Các nhóm rule:

- Profile management;
- Account management;
- Payer authentication;
- Positive/negative list;
- Counter velocity;
- Value-based velocity;
- Merchant threshold velocity;
- Change-detection velocity;
- Custom rules.

Rule có thể gắn theo MID, Transaction Processing ID hoặc Routing ID, với action pass/reject/warning.

### 5.3. Payment Processing Module

- Payment Initiator;
- Connector/API gateway hoặc ISO gateway;
- MID và credential;
- Key management;
- Token/PAN hash/masked card vault;
- Kết nối MPGS, NAPAS, acquirer và wallet.

### Điểm cần nhớ

Transaction Processing quyết định **đi đâu**, Risk quyết định **có được đi tiếp không**, Payment Processing quyết định **gửi như thế nào và bảo vệ dữ liệu ra sao**.

---

## Chương 6 - Operation Management Modules (trang 22-24)

### 6.1. Financial Processing

- Accounting giữa merchant và bank;
- Accounting giữa merchant và service provider;
- Processing fee/commission;
- Loyalty/promotion expense;
- Invoice integration;
- Reconciliation;
- Settlement.

Tài liệu dùng các quan hệ minh họa:

- Merchant: `Transaction Amount = Settlement Amount + Acquirer Processing Fee`;
- Service Provider: `Transaction Amount = Service Settlement + Service Processing Fee`;
- Revenue: chênh lệch giữa fee thu từ service provider và fee trả acquirer.

### 6.2. Historical Transaction

Record tối thiểu:

- Transaction date;
- MID, Service ID, processor;
- Payment method/card/wallet reference;
- Amount;
- Merchant/order/reference ID;
- Approval code/response code;
- Invoice ID;
- Reconciliation status;
- Settlement status;
- Request/response log.

### 6.3. Reporting

- Gateway processing fee;
- Volume theo MID/Service ID;
- Fee theo MID/Service ID;
- Pending settlement;
- Reconciliation mismatch;
- Volume qua MPGS/NAPAS;
- Các báo cáo tùy chỉnh.

### Khuyến nghị chuyển hóa

Cần tách rõ ba loại sổ:

1. Transaction operational store;
2. Financial/reconciliation ledger;
3. Analytics/reporting warehouse.

Không nên dùng một bảng transaction duy nhất cho cả real-time processing, kế toán và BI.

---

## Chương 7 - Chi tiết chức năng xử lý giao dịch (trang 25-33)

### 7.1. Transaction processing concept

Chuỗi xử lý:

`Web/App/Device/Partner -> MPMS -> Validate Service/MID -> Risk Rules -> Select Gateway/MID -> MPGS/NAPAS/Other`.

### 7.2. Configuration & synchronization

Tài liệu liệt kê 15 nhóm cấu hình đồng bộ:

1. Merchant profile;
2. Service provider profile;
3. Transaction processing profile;
4. Internal users;
5. Client users;
6. Service provider users;
7. Loyalty program;
8. Promotion campaign;
9. Loyalty & promotion processing;
10. Transaction processing config;
11. Risk config;
12. Payment processing config;
13. Financial processing;
14. History transaction;
15. Reporting.

### 7.3. Transaction through MPMS

Một giao dịch đồng thời kích hoạt nhiều flow phụ:

- Payment request/response;
- Risk validation;
- Lưu transaction history;
- Tạo invoice;
- Tính loyalty/promotion;
- Cập nhật account khách hàng;
- Đối soát và báo cáo.

Để tránh kéo dài latency, các bước không cần đồng bộ như report, loyalty notification, invoice và analytics nên xử lý event-driven sau khi payment result đã xác định.

### 7.4. Routing

Thứ tự lựa chọn được đề xuất:

1. Service ID;
2. Gateway theo loại thẻ nội địa/quốc tế;
3. MID;
4. Thuật toán Round Robin hoặc First-in-list;
5. Threshold về phí/volume/số giao dịch.

### 7.5. Risk Rules

#### Positive/negative lists

- Card/BIN/email/mobile good list;
- Card/BIN/email bad list;
- Merchant BIN/country/IP country bad list;
- Approved BIN list;
- Country + 3DS unauthenticated.

#### Velocity

- Số giao dịch theo ngày/tuần/tháng;
- Tổng chi tiêu theo ngày/tuần/tháng;
- Threshold theo merchant/service.

### 7.6. Payment Processing, KMS và Vault

Connector được chia làm:

- API Gateway: MPGS, NAPAS, wallet, gateway khác;
- ISO Gateway: Mastercard/NAPAS/other ISO 8583;
- KMS: khóa giao tiếp và PAN hash;
- Vault: encrypted PAN, hash, masked PAN, token, PAR, wallet info.

### 7.7. Financial flow

- Giao dịch được đối soát với acquirer;
- Kết quả gồm matched/mismatched và settled/unsettled;
- Loyalty/promotion có funding và accounting riêng;
- File đối soát có thể trao đổi qua SFTP;
- Tài liệu nhấn mạnh cần phối hợp trực tiếp với đội kế toán.

### 7.8. User Interface

Merchant interface:

- Dashboard volume, processing cost, revenue;
- Transaction search;
- Merchant/service/terminal config;
- Risk rule;
- Loyalty/promotion;
- User management;
- MFA.

Client interface:

- Online shopping;
- Account;
- Transaction history;
- Loyalty;
- MFA.

---

## Chương 8 - MPGS e-commerce implementation (trang 34-39)

### 8.1. Ba integration model

| Model | Ai thu thập card data | PCI scope tương đối | Đặc điểm |
|---|---|---|---|
| Hosted Checkout | Trang checkout do MPGS host | Thấp hơn | Nhanh triển khai, MPGS điều khiển trải nghiệm checkout |
| Hosted Session | Merchant UI, card fields/session do MPGS quản lý | Trung bình | Merchant tùy biến UI nhưng dùng Session ID thay FPAN |
| Direct Payment | Merchant trực tiếp thu PAN và gọi API | Cao | Linh hoạt nhất, yêu cầu PCI DSS nghiêm ngặt |

Tài liệu gợi ý có thể bắt đầu Hosted Session và tiến tới Direct Payment khi đạt yêu cầu PCI DSS.

### 8.2. API chính

- `INITIATE_CHECKOUT`;
- `CREATE_SESSION`, `UPDATE_SESSION`;
- `INITIATE_AUTHENTICATION`, `AUTHENTICATE_PAYER`;
- `AUTHORIZE`, `PAY`, `CAPTURE`;
- `VOID`, `REFUND`, `VERIFY`;
- Retrieve Order/Transaction;
- Token create/update/retrieve/delete/search;
- Reporting API.

### 8.3. 3DS sample flow

1. Tạo session;
2. Thu thập card info;
3. Kiểm tra BIN có hỗ trợ 3DS;
4. Gửi 3DS method data đến ACS;
5. Thực hiện frictionless hoặc challenge/OTP;
6. Nếu xác thực thành công thì gọi `VERIFY`;
7. Lưu first 8/last 4 và PAR thay vì lưu PAN không cần thiết.

### 8.4. Implementation tasks

- Phát triển MPMS/API;
- Làm việc pricing và merchant onboarding với acquirer;
- Ký hợp đồng;
- Tạo MSO/project MPGS;
- Setup test merchant;
- Integration test/DCF test;
- Production migration;
- Pilot.

---

## Chương 9 - Mô hình AFC 5 lớp (trang 40-45)

### Layer 1 - Fare Media

- Cash;
- EMV contactless card;
- QR;
- Mobile/device payment;
- Closed-loop transit card;
- E-wallet.

Mục tiêu là số hóa tiền mặt, chấp nhận thẻ ngân hàng, tạo e-ticket QR và hỗ trợ ví điện tử.

### Layer 2 - Front-end Equipment

- Bus validator/gate;
- Mobile device;
- Service desk;
- Inspector device.

### Layer 3 - Concentrator

- Terminal Management System;
- Usage Data Collection System.

### Layer 4 - Back Office

- Metro/Bus Management System;
- Fare Configuration & Management;
- Transit Back-Office.

### Layer 5 - Central Clearing House

- Clearing & settlement;
- Common reporting;
- Revenue partitioning giữa các operator.

### Mapping MPMS với AFC

- Channel/terminal -> Layer 2;
- Integration/MDM -> Layer 3;
- Merchant + Transaction Management -> Layer 4;
- Financial/History/Reporting -> Layer 5.

Tài liệu cho rằng Layer 4 và 5 có thể hợp nhất khi chỉ có một operator hoặc quan hệ giữa các bên đơn giản.

---

## Chương 10 - Phát triển MPMS cho transit (trang 46-51)

### 10.1. Hai module bổ sung

- **Fare Management**;
- **Device Management**.

### 10.2. Fare Management

#### Fare configuration

- Trip/fare;
- Vehicle;
- Terminal;
- Station;
- Fare type: flat, distance, time, multiple trips;
- MID/TID;
- Scheduler update fare;
- Đồng bộ với Transit Management System.

#### Ticket payment

Bus/Metro record gồm:

- Aggregation ID;
- Ticket number;
- Tap-in;
- Authorization;
- Tap-out nếu có;
- Capture;
- Payment information;
- Station;
- Payment status.

#### Payment list management

- Deny List;
- Debt Recovery List;
- FRR List;
- Zero Debt Recovery List;
- Zero Debt Recovery Reversal List;
- Version và scheduler để phân phối xuống terminal.

### 10.3. Device Management

- Device status: memory, hardware, firmware, location;
- Connection status/log;
- App version/working log;
- Deny-list version;
- EMV transit profile;
- MDM cập nhật app/profile và giám sát terminal.

### 10.4. Terminal Apps

Payment app:

- Ticket sale/printing;
- Mastercard/Visa contactless;
- NAPAS domestic card;
- QR payment;
- Device monitoring.

Bus transit app:

- GPS collection;
- Station tracking.

### 10.5. Transit APIs

Flow bổ sung:

- Tap-in status update/sync;
- Tap-out status update/sync;
- Deny-list update;
- Authorization nominal amount;
- Capture aggregated amount;
- Debt recovery;
- FRR;
- Zero debt recovery;
- Zero debt recovery reversal/void.

---

## Chương 11 - Tổng quan open-loop transit qua MPGS (trang 52-61)

### 11.1. Open-loop payment flow

Tap thẻ tại terminal tạo dữ liệu EMV/cryptogram, đi qua Transit Back-office/MPMS, acquirer/MPGS và card scheme đến issuer. Sau đó clearing/settlement được thực hiện qua acquirer và nostro bank tương ứng.

### 11.2. Retail-Like vs Known Fare

#### Mastercard Retail-Like

- Có thể real-time authorization hoặc deferred authorization;
- Nếu fail: deny list, debt recovery, FRR;
- Capture sau authorization thành công.

#### Visa Known Fare

- Giá vé được biết trước;
- Có real-time hoặc deferred authorization;
- Nếu fail: deny list, debt recovery, SLL;
- Capture amount thực tế sau authorization.

### 11.3. PAYG vs MTT

#### Mastercard PAYG

- Offline/deferred check tại terminal;
- Authorization nominal amount;
- Gom nhiều journey;
- Capture aggregated amount;
- Debt recovery + FRR khi thất bại.

#### Visa MTT

- Có thể Verify zero amount cho thẻ mới;
- Gom nhiều journey;
- Authorize tổng amount rồi capture;
- Debt recovery + SLL khi thất bại.

### 11.4. Bus vs Metro

- Bus có thể là known fare hoặc PAYG tùy mô hình tuyến/validator;
- Metro nhấn mạnh tap-in/tap-out và tính fare theo hành trình;
- Cả hai cần local checks, aggregation, deny-list và back-office đồng bộ.

---

## Chương 12 - Debt Recovery, FRR và SLL (trang 62-65)

### Debt recovery channels

1. Cardholder initiated - tại attended/unattended terminal;
2. Cardholder initiated - app/portal/call center;
3. Merchant/system initiated - chạy theo scheduler;
4. Card Present hoặc Card Not Present tùy kênh.

### Debt recovery lifecycle

1. Authorization thất bại;
2. Đưa card/account vào deny list;
3. Tạo debt record;
4. Thử thu nợ theo schedule hoặc theo yêu cầu hành khách;
5. Thành công: xóa deny list và cho phép đi tiếp;
6. Không thành công: chuyển FRR/SLL hoặc merchant chịu trách nhiệm theo classification.

### FRR/SLL

- Dành cho khoản nợ không thu hồi được;
- Chia sẻ trách nhiệm giữa transit merchant và issuer trong giới hạn;
- Thường áp dụng cho giao dịch contactless đầu tiên không được phê duyệt;
- Phụ thuộc rule thị trường/quốc gia.

---

## Chương 13 - Mastercard Bus through MPGS (trang 66-98)

### 13.1. Phạm vi triển khai

| Mô hình | L2/L3 certification | Auto debt recovery | Cardholder debt recovery | FRR |
|---|---:|---:|---:|---:|
| Retail-like real-time | Có | Không | Không | Không |
| Retail-like deferred | Có | Có | Có | Có |
| PAYG | Có | Có | Có | Có |

### 13.2. Retail-Like - Real-time Authorization (trang 68-72)

- Terminal kiểm tra card và gửi authorization ngay;
- Chỉ cho entry khi issuer approve;
- Capture actual amount sau authorization;
- Unrecoverable/not claimable response có thể được blacklist để giảm failed authorization cost;
- Cần đội hỗ trợ whitelist khi issuer/cardholder yêu cầu.

### 13.3. Retail-Like - Deferred Authorization (trang 73-77)

- Terminal kiểm tra expiry, deny list và CDA;
- Cho hành khách đi trước;
- Gửi authorization khi có kết nối hoặc sau entry;
- Nếu fail thì debt recovery và FRR;
- Request được đánh dấu deferred/resubmission và có `referenceOrderId`.

### 13.4. PAYG (trang 78-83)

- Deferred authorization;
- Authorization nominal amount ở first tap;
- Aggregation nhiều journey;
- Capture tổng tiền ở cuối chu kỳ;
- Tài liệu nêu ví dụ giới hạn aggregation tối đa 14 ngày và 1.000.000 VND;
- FRR được nêu với giới hạn minh họa 50.000 VND cho thị trường Việt Nam;
- Chargeback protection phụ thuộc correct message identification, issuer approval, CVM/aggregated limit và presentment trong 14 ngày.

### 13.5. Merchant Initiated Debt Recovery (trang 84-89)

Response code được phân nhóm:

- **Recoverable:** tiếp tục retry debt recovery;
- **Temporarily Recoverable:** retry theo lịch;
- **Unrecoverable:** có thể chuyển FRR claim;
- **Not Claimable:** merchant chịu trách nhiệm, không claim.

API MIDR sử dụng:

- Debt amount;
- `transaction.source = MERCHANT`;
- `DEBT_RECOVERY_MERCHANT_INITIATED`;
- Transportation mode;
- `referenceOrderId`;
- `transaction.resubmission = true`;
- Capture theo authorization thành công.

### 13.6. First Ride Risk (trang 90-92)

- Áp dụng cho một số decline classification;
- FRR thu hồi value nhưng không tự động xóa card khỏi deny list;
- Muốn xóa deny list cần debt recovery non-zero để xác minh card status;
- Flow capture phải tham chiếu dữ liệu authorization fail ban đầu.

### 13.7. Zero Debt Recovery (trang 93-98)

- Cardholder liên hệ call center/service desk;
- Hệ thống thực hiện debt recovery/verification;
- Nếu thành công thì cập nhật deny-list;
- Có thể cần void/reversal để không giữ/thu amount không mong muốn;
- Tài liệu phân biệt trường hợp Retail-like deferred và PAYG.

---

## Chương 14 - Visa Bus through MPGS (trang 99-131)

### 14.1. Phạm vi

| Mô hình | L2/L3 certification | Auto debt recovery | Cardholder debt recovery | First ride/shared liability |
|---|---:|---:|---:|---:|
| KFT real-time | Có | Không | Không | Không |
| KFT deferred | Có | Có | Có | Không trong bảng phạm vi |
| MTT | Có | Có | Có | Có |

### 14.2. Known Fare - Real-time (trang 101-105)

- Fare đã biết;
- Authorization actual amount;
- Nếu approved thì capture actual amount;
- Nếu fail thì deny entry và cập nhật deny list;
- Terminal cần gửi transit/KFT indicators chính xác.

### 14.3. Known Fare - Deferred (trang 106-110)

- Offline checks: CDA, expiry, deny list;
- Cho entry trước;
- Gửi deferred authorization actual amount;
- Capture sau approve;
- Debt recovery khi fail.

### 14.4. Mobility & Transport Transaction - MTT (trang 111-117)

- Deferred authorization/verify thẻ mới;
- Verify zero/new card trước khi aggregation;
- Tổng hợp hành trình;
- Authorize aggregated amount;
- Capture aggregated amount;
- Tài liệu có nhiều sequence để mô tả card mới, card đã biết, journey tiếp theo và kết thúc aggregation.

### 14.5. MIDR, SLL và Zero Debt Recovery (trang 118-131)

- Flow tương tự Mastercard nhưng mapping response code và liability rule theo Visa;
- Visa section sử dụng khái niệm Shared Liability Limit;
- Zero debt recovery dùng authorize/void hoặc reversal để kiểm tra trạng thái và xử lý deny list;
- Cần chuẩn hóa chính xác rule với acquirer/Visa trước khi code vì tài liệu có chỗ sử dụng thuật ngữ FRR/SLL lẫn nhau.

---

## Chương 15 - Mastercard Metro through MPGS (trang 132-158)

### 15.1. Phạm vi

PAYG metro hỗ trợ:

- L2/L3 certification;
- Auto debt recovery;
- Cardholder debt recovery;
- First Ride Risk.

### 15.2. PAYG Metro (trang 134-142)

- Tap-in tại ga vào;
- Local checks: deny list, expiry, CDA;
- First tap authorization nominal amount;
- Tap-out tại ga ra;
- Fare engine tính giá dựa trên hành trình;
- Có thể gom nhiều journey trong cùng aggregation period;
- Capture aggregated amount;
- Open gate/tap-out gate behavior cần được xác định rõ trong trường hợp thiếu tap-out hoặc authorization fail.

### 15.3. MIDR/FRR/Zero Debt (trang 143-158)

Các flow giống Mastercard Bus nhưng `transportationMode = TRAIN`:

- Auto debt recovery theo scheduler;
- Phân loại response code;
- FRR claim cho khoản đủ điều kiện;
- Call center/service desk hỗ trợ zero debt recovery;
- Update/replicate deny-list xuống gate/terminal.

---

## Chương 16 - Visa Metro through MPGS (trang 159-186)

### 16.1. MTT Metro

- Tap-in/tap-out;
- Xác minh card mới;
- Aggregation journey;
- Authorize aggregated amount;
- Capture aggregated amount;
- Có các nhánh card đã known, card new, journey tiếp theo và kết thúc aggregation.

### 16.2. MIDR và liability

- Auto debt recovery;
- Cardholder initiated debt recovery;
- Response-code classification;
- Shared liability/first-ride mechanism;
- Zero debt recovery và reversal.

### 16.3. Điểm cần làm rõ

Tài liệu sử dụng cả nhãn **First Ride Risk** và **Shared Liability Limit** trong phần Visa Metro. Cần yêu cầu khách/acquirer cung cấp rulebook và mapping chính thức để tránh implement sai claim/liability flow.

---

## Chương 17 - Kế hoạch triển khai Open-loop Metro (trang 187-194)

### 17.1. Fare Management backlog

1. Tạo transit account cho client;
2. Xây list management;
3. Xây Debt Recovery/FRR/Zero Debt Recovery functions;
4. Automated Debt Recovery;
5. Kênh hành khách chủ động trả nợ;
6. Transaction history trên client app;
7. Inspector checking system;
8. Fare Management API collection;
9. Fare Pricing và tích hợp Transit Management System;
10. Fare payment processing theo từng transit model.

### 17.2. Transaction Processing backlog

1. Transaction Data Collection phù hợp PCI DSS;
2. Internal API và MPGS API;
3. Aggregation & Risk Management;
4. Encryption/Decryption và Transaction Storage.

### 17.3. Terminal & Device backlog

- Payment service;
- QR payment;
- Device status service;
- Device Management module.

### 17.4. Certification backlog

1. Tạo MSO transit;
2. Thảo luận pricing/onboarding/terminal certification;
3. Ký hợp đồng transit merchant;
4. Hoàn tất thủ tục terminal certification;
5. Setup test;
6. Setup merchant trên MSO test;
7. Test transit transaction;
8. Complete terminal certification;
9. Sign-off;
10. Production migration.

---

## Chương 18 - Biometric for Transit (trang 195)

Chỉ là placeholder “Will be updated after discussion”. Không có requirement, architecture hoặc flow.

---

# 5. Kiến trúc hợp nhất rút ra từ tài liệu

```mermaid
flowchart LR
    subgraph Channels[Channels & Front-end]
        WEB[Website]
        APP[Mobile App]
        TERM[POS / Validator / Gate]
        DESK[Service Desk]
        INS[Inspector Device]
        PARTNER[Partner Systems]
    end

    subgraph Edge[Integration & Device Layer]
        API[API Gateway / Partner Integration]
        MDM[MDM / Terminal Management]
        UDC[Usage Data Collection]
    end

    subgraph MerchantDomain[Merchant Management]
        MST[Merchant / Service / Terminal]
        IAM[Account & Access]
        LP[Loyalty & Promotion]
        FARE[Fare Management]
        DEVICE[Device Management]
    end

    subgraph TxDomain[Transaction Management]
        TP[Transaction Processing]
        RISK[Risk & Fraud]
        PAY[Payment Processing]
        KMS[KMS / HSM Boundary]
        VAULT[Token & Card Data Vault]
    end

    subgraph Ops[Operations]
        HIST[Transaction History]
        FIN[Financial / Reconciliation / Settlement]
        REPORT[Reporting & Analytics]
        DEBT[Debt Recovery / FRR / SLL]
    end

    subgraph External[External Payment Ecosystem]
        MPGS[MPGS]
        NAPAS[NAPAS]
        ACQ[Acquirer]
        WALLET[E-Wallet]
        SCHEME[Card Schemes / Issuers]
    end

    Channels --> Edge
    API --> MST
    API --> TP
    MDM --> DEVICE
    UDC --> FARE
    MST --> TP
    IAM --> TP
    LP --> TP
    FARE --> TP
    DEVICE --> TP
    TP --> RISK --> PAY
    PAY <--> KMS
    PAY <--> VAULT
    PAY --> External
    TP --> HIST
    TP --> FIN
    HIST --> REPORT
    FIN --> REPORT
    TP --> DEBT
    DEBT --> FARE
    DEBT --> PAY
```

## 5.1. Ranh giới trách nhiệm đề xuất

| Domain | Trách nhiệm chính | Không nên chịu trách nhiệm |
|---|---|---|
| Fare Management | Hành trình, fare rule, aggregation, tap status, deny/debt list | Lưu PAN rõ hoặc trực tiếp xử lý settlement scheme |
| Transaction Processing | Idempotency, routing, state transition, retry | Kế toán tổng hợp và BI dài hạn |
| Risk | Rule evaluation, velocity, deny/allow list, action | Gọi gateway trực tiếp nếu không qua orchestration |
| Payment Processing | Gateway adapter, ISO/API mapping, credential, timeout/reversal | Tính fare hoặc sở hữu client loyalty |
| Vault/KMS | Token/PAN encryption, key lifecycle | Business reporting |
| Financial | Reconciliation, settlement, fee, commission, invoice | Xử lý authorization latency-critical |
| Device Management | App/config/profile/version/health | Quyết định tài chính cuối cùng |

---

# 6. Luồng nghiệp vụ end-to-end được hợp nhất

## 6.1. Onboarding và cấu hình

```mermaid
flowchart TD
    A[Merchant/Transit Operator ký hợp đồng Acquirer] --> B[Acquirer cấp MID/MCC và pricing]
    B --> C[MPGS/NAPAS tạo merchant/MSO/project]
    C --> D[MPMS tạo Merchant Profile]
    D --> E[Tạo Service Provider / Service ID]
    E --> F[Tạo TID/Terminal/Station]
    F --> G[Tạo Routing Profile]
    G --> H[Tạo Risk Rules]
    H --> I[Tạo Payment Connector & Credentials]
    I --> J[Tạo Fare/Aggregation Rules]
    J --> K[Publish cấu hình xuống services/terminal]
    K --> L[Test -> Certification -> Pilot -> Production]
```

## 6.2. Flow tap-in/tap-out PAYG/MTT

```mermaid
stateDiagram-v2
    [*] --> CardPresented
    CardPresented --> LocalRejected: Expired / Deny list / CDA fail
    CardPresented --> TapInAccepted: Local checks pass
    TapInAccepted --> InitialValidation
    InitialValidation --> ActiveJourney: Nominal auth or Verify succeeds
    InitialValidation --> DebtCreated: Authorization/verify fails after deferred entry
    ActiveJourney --> TapOutReceived
    TapOutReceived --> FareCalculated
    FareCalculated --> AggregationOpen: More journeys allowed
    AggregationOpen --> TapInAccepted: Next journey
    FareCalculated --> FinalPayment: Aggregation closed
    FinalPayment --> Paid: Authorize/Capture succeeds
    FinalPayment --> DebtCreated: Final payment fails
    DebtCreated --> DenyListed
    DenyListed --> DebtRecovery
    DebtRecovery --> Paid: Recovery succeeds
    DebtRecovery --> FRR_SLL: Eligible unrecoverable/temporary failure
    DebtRecovery --> MerchantLiability: Not claimable
    Paid --> [*]
    LocalRejected --> [*]
    FRR_SLL --> [*]
    MerchantLiability --> [*]
```

## 6.3. Nguyên tắc xử lý lỗi

- Phân biệt **business decline** và **technical failure**;
- Không đưa card vào deny list khi decline do lỗi kỹ thuật theo yêu cầu triển khai ở trang 188;
- Authorization timeout phải có inquiry/reversal, không tự động retry mù;
- Dùng idempotency/reference order để chống duplicate;
- Capture chỉ thực hiện khi authorization/state hợp lệ;
- Debt recovery retry phải có lịch và giới hạn;
- State của terminal, back office và payment gateway phải được reconciliation.

---

# 7. Ma trận so sánh Mastercard và Visa trong tài liệu

| Tiêu chí | Mastercard | Visa |
|---|---|---|
| Known fare / retail-like | Retail-Like Acceptance | Known Fare Transaction - KFT |
| Aggregated transit | Pay As You Go - PAYG | Mobility & Transport Transaction - MTT |
| First validation | Nominal authorization thường được nhấn mạnh | Verify zero/new card hoặc authorization tùy flow |
| Final collection | Capture aggregated amount | Authorize aggregated amount rồi capture trong các flow mô tả |
| Deferred operation | Có | Có |
| Debt recovery | MIDR | MIDR |
| Liability mechanism | FRR | SLL/first-ride mechanism theo cách tài liệu trình bày |
| Bus | Retail-like/PAYG | KFT/MTT |
| Metro | PAYG | MTT |
| API indicator | `knownFare` hoặc `aggregatedFare` + mode URBAN_BUS/TRAIN | Tài liệu mô tả flow nhưng cần xác nhận field/indicator chính thức với acquirer |

> Ma trận trên phản ánh đúng logic của tài liệu khách hàng, không thay thế rulebook/certification guide chính thức của scheme.

---

# 8. Các thực thể dữ liệu chính có thể rút ra

## 8.1. Merchant & Configuration

- Merchant;
- Acquirer Contract;
- Merchant Acquiring Profile;
- MID;
- MCC;
- Service Provider;
- Service ID;
- TID/Terminal;
- Payment Gateway Connector;
- Transaction Routing Profile;
- Transaction Processing Profile;
- Risk Profile;
- Pricing/Fee Profile.

## 8.2. Customer & Payment Instrument

- Client Profile;
- KYC Status;
- Authentication Method;
- Card Reference;
- Wallet Reference;
- Token;
- PAN Hash;
- Masked PAN;
- PAR;
- Loyalty Account.

## 8.3. Transit

- Transit Operator;
- Route/Line;
- Vehicle/Train;
- Station/Stop;
- Journey;
- Tap Event;
- Ticket;
- Fare Rule;
- Fare Product;
- Aggregation Cycle;
- Fare Calculation;
- Inspector Check;
- Device/Validator.

## 8.4. Payment & Operations

- Payment Order;
- Payment Transaction;
- Authorization;
- Capture;
- Void/Reversal;
- Refund;
- Gateway Request/Response;
- Clearing Record;
- Settlement Record;
- Reconciliation Batch;
- Invoice;
- Debt;
- Debt Recovery Attempt;
- Deny List Entry;
- FRR/SLL Claim;
- Financial Ledger Entry;
- Processing Fee/Commission.

## 8.5. State tối thiểu cần chuẩn hóa

### Journey/Aggregation

- `NEW`;
- `TAPPED_IN`;
- `TAPPED_OUT`;
- `FARE_CALCULATED`;
- `AGGREGATING`;
- `READY_TO_COLLECT`;
- `COLLECTED`;
- `DEBT`;
- `CLOSED`.

### Payment

- `RECEIVED`;
- `VALIDATING`;
- `ROUTED`;
- `AUTHORIZED`;
- `DECLINED`;
- `CAPTURED`;
- `REVERSED`;
- `REFUNDED`;
- `RECONCILED`;
- `SETTLED`;
- `MISMATCH`.

### Debt

- `CREATED`;
- `SCHEDULED`;
- `RECOVERY_IN_PROGRESS`;
- `RECOVERED`;
- `TEMPORARILY_RECOVERABLE`;
- `UNRECOVERABLE`;
- `NOT_CLAIMABLE`;
- `FRR_SLL_CLAIMED`;
- `WRITTEN_OFF`.

---

# 9. Danh mục API cần xây dựng

## 9.1. Merchant/Channel APIs

- Create payment/order;
- Query transaction/order;
- Authorize/pay/capture/void/refund;
- Tokenize/manage token;
- Client card/wallet management;
- Loyalty balance/earn/burn;
- Transaction history;
- Merchant/service/terminal configuration.

## 9.2. Transit APIs

- Tap-in update;
- Tap-out update;
- Tap status synchronization;
- Fare calculation;
- Aggregation create/update/close;
- Deny-list version download;
- Debt recovery create/attempt;
- FRR/SLL create/claim;
- Zero debt recovery;
- Zero debt recovery reversal;
- Inspector validation;
- Journey/travel history;
- Terminal heartbeat/status/log.

## 9.3. Gateway APIs

MPGS:

- Session management;
- 3DS authentication;
- Verify;
- Authorize/Pay;
- Capture;
- Void/Refund;
- Retrieve order/transaction;
- Token APIs;
- Reporting.

NAPAS/Acquirer:

- Authorization ISO 8583 hoặc API;
- Clearing file;
- Settlement file;
- Reconciliation file;
- Key exchange;
- Terminal/MID configuration.

## 9.4. Internal APIs/events

- Merchant configuration published;
- Routing profile changed;
- Risk rule changed;
- Payment authorized/declined;
- Capture completed;
- Journey completed;
- Fare calculated;
- Debt created/recovered;
- Deny-list changed;
- Reconciliation completed;
- Settlement completed;
- Device status changed.

---

# 10. Bảo mật và tuân thủ được đề cập

## 10.1. Nội dung có trong tài liệu

- SSL/TLS cho message exchange;
- MFA cho merchant/client portal;
- PCI DSS cho payment processing;
- KMS và đồng bộ khóa;
- PAN hash, masked PAN, encrypted PAN;
- Token vault/card data vault;
- Tách card data khỏi hệ thống không cần thiết;
- Không lưu dữ liệu Mastercard Contactless nhạy cảm sau authorization;
- EMV/CDA và L2/L3 terminal certification;
- Device/firmware/app/profile monitoring;
- Audit transaction request/response.

## 10.2. Nội dung còn thiếu cần bổ sung vào thiết kế

- HSM architecture và key ceremony;
- Key rotation/dual control/split knowledge;
- PCI DSS scope diagram/CDE segmentation;
- Zero-trust/service authentication;
- OAuth2/OIDC và RBAC/ABAC chi tiết;
- Secrets management;
- Encryption at rest và field-level encryption;
- Log masking/redaction;
- Data retention và deletion policy;
- Fraud model governance;
- Incident response;
- Vulnerability management/penetration testing;
- Disaster recovery/BCP;
- Audit trail bất biến;
- Compliance với quy định dữ liệu và thanh toán tại Việt Nam.

---

# 11. Yêu cầu triển khai cụ thể đáng chú ý ở trang 188-194

## 11.1. Deny list và debt recovery

- Sau authorization bị issuer decline, back office phải phát hành deny-list đến terminal/middle office trong vòng **60 phút**;
- Không đưa card vào deny list nếu decline do technical reason;
- Liên kết deny/white list với PAR nếu có;
- Sau debt recovery approve, xóa card khỏi deny-list và phân phối cập nhật trong vòng **60 phút**;
- Nếu issuer trả PAN trong response, dùng PAN đó cho CNP debt recovery theo yêu cầu tài liệu;
- Tự động schedule debt recovery;
- Số lần và interval phải configurable;
- Tài liệu dẫn khuyến nghị tối đa **3 debt recovery attempts/tuần**;
- Không retry vô hạn;
- Nếu hành khách trả nợ bằng account/payment method khác, chỉ nên xóa deny-list sau nominal authorization thành công với card bị deny.

## 11.2. Travel history và inspector

- Lưu chi tiết aggregated journey: ngày, vị trí, fare;
- Cung cấp travel history tối thiểu **120 ngày**;
- Inspector phải kiểm tra real-time card đã check-in hay chưa.

## 11.3. Transaction collection và PCI DSS

- Thu thập transaction ở cả entry và exit;
- Thu thập PAN token, application cryptogram, route/stop/time/transaction ID;
- Thu cả failed eligibility attempts để phân tích failure pattern;
- Không lưu sensitive Mastercard contactless data sau authorization;
- Card data phải được tách khỏi hệ thống không có nhu cầu càng sớm càng tốt.

## 11.4. Aggregation

- Có thể dừng aggregation sau số journey định trước hoặc giảm limit với repeat offender;
- Rule khác nhau theo card scheme;
- Khi chưa có active aggregation phải gửi nominal authorization;
- Mastercard aggregation period tối đa được nêu là **14 ngày**;
- Aggregated amount nên thấp hơn scheme limit để giảm chargeback risk;
- Gửi ATC update ít nhất mỗi **20 lần sử dụng** kể từ authorization/ATC update gần nhất theo yêu cầu tài liệu.

---

# 12. Các khoảng trống cần làm rõ với khách hàng

## 12.1. Phạm vi và ownership

1. MPMS có phải payment orchestrator hay đồng thời là Transit Back Office?
2. Fare engine nằm trong MPMS hay hệ thống Transit Management hiện hữu?
3. Ai sở hữu Central Clearing House và revenue partitioning?
4. Acquirer nào xử lý NAPAS, Mastercard, Visa?
5. Có một hay nhiều acquirer/MID cho mỗi operator?
6. Settlement đi trực tiếp về operator hay qua merchant trung tâm?

## 12.2. Nghiệp vụ transit

7. Bus áp dụng single tap, tap-in/tap-out hay hỗn hợp?
8. Metro xử lý missing tap-out thế nào?
9. Fare capping theo ngày/tuần/tháng có yêu cầu không?
10. Transfer discount/interchange giữa bus-metro thế nào?
11. Multiple operator revenue partitioning dùng rule gì?
12. Aggregation đóng theo thời gian, amount, số journey hay schedule?
13. Fare adjustment sau khi capture xử lý thế nào?
14. Inspector check online hay phải hỗ trợ offline?

## 12.3. Payment/risk

15. Model nào được chọn cho phase 1: real-time, deferred, PAYG hay MTT?
16. Response-code mapping chính thức của acquirer/scheme là gì?
17. FRR/SLL limit và eligibility chính thức tại Việt Nam?
18. Debt recovery retry policy chính thức?
19. Deny-list key dùng PAN hash, token hash hay PAR?
20. Technical decline có retry/reversal/inquiry rule nào?
21. Chargeback/dispute workflow do hệ thống nào quản lý?
22. Có tokenization/network token hay chỉ gateway token?

## 12.4. Thiết bị và vận hành

23. Terminal vendor/OS/SDK nào?
24. Terminal có Secure Element/SAM/HSM integration không?
25. Offline transaction capacity và store-and-forward?
26. Thời gian mở gate tối đa bao nhiêu mili giây?
27. MDM là sản phẩm sẵn có hay tự xây?
28. Firmware/app rollout có canary/rollback không?
29. L2/L3 certification đã có hay phải làm mới?

## 12.5. NFR và bảo mật

30. TPS peak tại giờ cao điểm?
31. Số terminal/ga/tuyến dự kiến?
32. SLA/availability và RTO/RPO?
33. Latency budget cho tap-in/tap-out?
34. Data retention cho card, journey, logs, financial records?
35. PCI DSS scope và đơn vị chịu chứng nhận?
36. Kiến trúc DR multi-site/multi-region?
37. Quy định residency và chia sẻ dữ liệu với MPGS/acquirer?
38. Cơ chế audit và segregation of duties?

---

# 13. Đánh giá chất lượng tài liệu

## Điểm mạnh

- Cấu trúc từ nền tảng card payment đến kiến trúc, flow và implementation;
- Phân tách khá rõ Merchant/Transaction/Operation;
- Có sequence diagram cho success/failure/deferred/debt recovery;
- Bao phủ cả bus và metro;
- Nhận diện đúng các thành phần khó: aggregation, deny list, debt recovery, FRR/SLL, KMS/vault, reconciliation và certification;
- Có backlog triển khai tương đối thực tế ở cuối tài liệu.

## Hạn chế

- Nhiều trang lặp flow, khó truy vết nếu không có chỉ mục;
- Một số thuật ngữ/tiêu đề không nhất quán;
- Chưa có API schema và error contract;
- Chưa có data model;
- Chưa có state machine chính thức;
- Chưa có NFR/sizing/SLA;
- Chưa mô tả HA/DR/observability;
- Chưa có security design đủ sâu;
- Timeline/status/RACI trong bảng triển khai còn trống;
- Chương biometric chưa có nội dung;
- Một số scheme limit/rule phải xác minh lại trong quá trình certification.

## Xếp loại tài liệu

- **Business/solution concept:** Tốt;
- **Functional blueprint:** Khá tốt;
- **Architecture specification:** Trung bình, cần chi tiết hóa;
- **Implementation specification/SRS:** Chưa đủ;
- **Certification handbook:** Chỉ là định hướng, không thay thế tài liệu chính thức của acquirer/card scheme.

---

# Phụ lục A - Chỉ mục chi tiết theo trang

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

# Phụ lục B - Kết luận dành cho dự án Payment Hub Metro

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
