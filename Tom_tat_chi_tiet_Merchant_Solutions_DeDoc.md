# BẢN TÓM TẮT NỘI DUNG CHI TIẾT & CHỈ MỤC BÁO CÁO - MERCHANT SOLUTIONS (MPMS & TRANSIT PAYMENTS)

> **Nguồn tài liệu gốc:** Tài liệu thiết kế giải pháp `Merchant solutions.pdf` - 195 trang.  
> **Mục đích tài liệu này:** Chuyển hóa toàn bộ nội dung báo cáo giải pháp tổng thể thành bản tóm tắt tiếng Việt mượt mà, dễ tiếp cận nhất. **Tất cả các phần đều trích dẫn chính xác Trang PDF tương ứng (`Merchant solutions.pdf`)** để bạn tra cứu tài liệu gốc một cách nhanh chóng. Các thuật ngữ quốc tế, tên API, tên quy trình và viết tắt đều được giữ nguyên trong ngoặc tròn `()`.

---

## 0. Hướng Dẫn Đọc Nhanh Theo Vai Trò (Quick Reading Guide by Role)

| Vai trò trong dự án | Các phần trọng tâm nên đọc trước | Trích dẫn trang PDF gốc | Kết quả thu hoạch được |
|---|---|---|---|
| **Ban Giám Đốc / Product Owner** | Mục 1 (Tóm tắt điều hành) & Mục 5 (Ma trận so sánh) | Trang 1-10, 40-45, 187-194 | Nắm tổng thể Mô hình kinh doanh (Business Model), phạm vi thu vé tự động (AFC Scope) và khối lượng công việc. |
| **Kiến trúc sư Giải pháp (Solution Architect)** | Mục 1.2, Mục 4 (Chương 3 - 10) & Mục 6 (Rủi ro kiến trúc) | Trang 11-33, 41-51, 187-193 | Hiểu ranh giới hệ thống, cách phân chia module, giao tiếp giữa các thành phần và phương án quản lý dữ liệu thẻ. |
| **Kỹ sư Thanh toán (Payment Engineer)** | Mục 4 (Chương 7 - 8, Chương 11 - 16) | Trang 25-39, 52-186 | Hiểu cơ chế định tuyến (Routing), quản lý rủi ro (Risk), tích hợp cổng MPGS/NAPAS và luồng xử lý giao dịch. |
| **Kỹ sư Giao thông (Transit / AFC Engineer)** | Mục 4 (Chương 9 - 10, Chương 13 - 16) | Trang 40-65, 132-186 | Nắm vững quy trình tính vé (Fare), thiết bị đầu cuối (Terminal), quẹt vào/ra (Tap-in/out) và gom giao dịch (Aggregation). |
| **Chuyên viên Vận hành & Rủi ro (Ops & Risk)** | Mục 4 (Chương 12, 13, 14, 15, 16 - Các phần Nợ & Deny List) | Trang 29-32, 62-65, 84-98, 118-131, 143-158, 171-186 | Nắm rõ quy trình quản lý danh sách chặn (Deny List), truy thu nợ (Debt Recovery) và bồi hoàn rủi ro (FRR/SLL). |
| **Quản lý Dự án (PM / Delivery Manager)** | Mục 2 (Bản đồ 18 chương) & Mục 7 (Kế hoạch lập BRD/SRS) | Trang 39, 187-194 | Nắm tiến độ triển khai, các mốc chứng nhận thiết bị (Certification) và lộ trình chuyển giao dự án. |

---

# 1. TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY) *(Nguồn PDF: Trang 1-13)*

## 1.1. Luận Điểm Cốt Lõi Của Báo Cáo *(Nguồn PDF: Trang 10, 12)*

Tài liệu đề xuất xây dựng **Hệ thống Quản lý Thanh toán Chấp nhận Thẻ (Merchant Payment Management System - MPMS)** đóng vai trò làm một lớp điều phối trung tâm (Central Orchestration Layer) kết nối 4 thành phần chính:

```mermaid
flowchart LR
    SUBGRAPH1[1. Kênh tiếp nhận & Thiết bị<br/>Web, App, POS, Validator, Metro Gate<br/>Nguồn PDF: Trang 6-9, 40]
    SUBGRAPH2[2. Nghiệp vụ Merchant & Transit<br/>Hồ sơ Merchant, Dịch vụ, Giá vé, Khách hàng<br/>Nguồn PDF: Trang 14-18, 48]
    SUBGRAPH3[3. Hạ tầng Thanh toán<br/>MPGS, NAPAS, Acquirer, Ví điện tử, Card Schemes<br/>Nguồn PDF: Trang 8, 31, 34]
    SUBGRAPH4[4. Vận hành Tài chính<br/>Lịch sử giao dịch, Hóa đơn, Đối soát, Báo cáo<br/>Nguồn PDF: Trang 22-24, 32]

    MPMS[HỆ THỐNG MPMS CENTRAL HUB<br/>Nguồn PDF: Trang 10, 12]

    SUBGRAPH1 <--> MPMS
    SUBGRAPH2 <--> MPMS
    MPMS <--> SUBGRAPH3
    MPMS <--> SUBGRAPH4
```

Hệ thống MPMS không chỉ là một Cổng thanh toán (Payment Gateway) đơn thuần, mà đồng thời đảm nhiệm **4 Vai trò chính**:

1. **Điều phối thanh toán (Payment Orchestration):** Tiếp nhận giao dịch, kiểm tra tham số, chọn Ngân hàng/Gateway tối ưu, chuyển tiếp yêu cầu và theo dõi trạng thái. *(Nguồn PDF: Trang 20, 26, 29)*
2. **Quản lý Merchant & Dịch vụ (Merchant & Service Management):** Quản lý hồ sơ đơn vị chấp nhận thanh toán, nhà cung cấp dịch vụ, mã MID, mã TID, mã nhóm ngành (MCC) và phân quyền truy cập. *(Nguồn PDF: Trang 15-17)*
3. **Quản lý Vận hành & Rủi ro (Risk & Financial Operations):** Kiểm soát gian lận, chặn rủi ro, đối chiếu dữ liệu (Reconciliation), quyết toán (Settlement), tính phí và xuất báo cáo. *(Nguồn PDF: Trang 20, 23, 30, 32)*
4. **Mở rộng Thanh toán Giao thông (Transit Extension):** Quản lý bảng giá vé, hành trình chuyến đi, quản lý thiết bị soát vé, danh sách chặn (Deny List), truy thu nợ (Debt Recovery) và gom giao dịch (Aggregation). *(Nguồn PDF: Trang 40-65, 188-193)*

---

## 1.2. Phân Chia Các Khối Module Chức Năng (Core Functional Modules) *(Nguồn PDF: Trang 11-24, 46-51)*

Tài liệu chia MPMS thành **3 Nhóm module nền tảng** và **1 Nhóm module mở rộng cho giao thông**:

```mermaid
flowchart TB
    subgraph MM[A. Khối Quản lý Merchant - Trang 14-18 PDF]
        M1[Quản lý Merchant / Dịch vụ / Thiết bị<br/>Merchant/Service/Terminal Management]
        M2[Quản lý Tài khoản & Phân quyền<br/>Account & Access Management]
        M3[Chương trình Khách hàng thân thiết<br/>Loyalty & Promotion]
    end

    subgraph TM[B. Khối Xử lý Giao dịch - Trang 19-21 PDF]
        T1[Xử lý & Điều phối Giao dịch<br/>Transaction Processing]
        T2[Quản lý Rủi ro & Gian lận<br/>Risk Management Engine]
        T3[Kết nối Thanh toán & Mã hóa<br/>Payment Processing & Tokenization]
    end

    subgraph OM[C. Khối Vận hành Tài chính - Trang 22-24 PDF]
        O1[Xử lý Tài chính & Kế toán<br/>Financial Processing]
        O2[Nhật ký Lịch sử Giao dịch<br/>Historical Transaction Ledger]
        O3[Hệ thống Báo cáo & Thống kê<br/>Reporting Subsystem]
    end

    subgraph TE[D. Khối Mở rộng Giao thông - Trang 46-51 PDF]
        E1[Quản lý Giá vé & Hành trình<br/>Fare & Journey Management]
        E2[Quản lý & Giám sát Thiết bị<br/>Device Management & MDM]
        E3[Quản lý Nợ & Danh sách Chặn<br/>Deny List & Debt Recovery]
    end

    MM --> TM
    TE --> TM
    TM --> OM
```

---

# 2. BẢN ĐỒ TỔNG THỂ 18 CHƯƠNG CỦA TÀI LIỆU GỐC

| Chương | Trang PDF | Chủ đề chuyên môn | Nội dung cốt lõi cần nắm |
|---:|---:|---|---|
| **Chương 1** | 1-5 | Mô hình thanh toán thẻ 4 bên | Định nghĩa vai trò 4 bên: Merchant, Acquirer, Issuer, Cardholder; Phân biệt Authorization, Clearing, Settlement. |
| **Chương 2** | 6-10 | Luồng thanh toán & Vai trò MPMS | Phân tích luồng POS bán lẻ, E-commerce, cổng MPGS, NAPAS và vị trí đứng của MPMS. |
| **Chương 3** | 11-13 | Tổng quan các Module MPMS | Sơ đồ kiến trúc 9 module cốt lõi và các luồng tương tác nội bộ/đối tác. |
| **Chương 4** | 14-18 | Quản lý Đơn vị Chấp nhận Thanh toán | Chi tiết chức năng quản lý Merchant, Service Provider, Terminal, Account và Loyalty. |
| **Chương 5** | 19-21 | Quản lý Giao dịch | Bộ điều phối giao dịch (Processing), Quản lý rủi ro (Risk) và Kết nối thanh toán (Payment Connectors). |
| **Chương 6** | 22-24 | Quản lý Vận hành & Tài chính | Quy trình ghi sổ kế toán (Accounting), đối soát (Reconciliation), quyết toán (Settlement) và báo cáo. |
| **Chương 7** | 25-33 | Các Chức năng Xử lý Giao dịch | Bộ định tuyến (Routing Engine), Quy tắc rủi ro (Risk rules), Kho mã hóa (Vault/KMS) và Giao diện người dùng. |
| **Chương 8** | 34-39 | Tích hợp Cổng MPGS E-commerce | So sánh Hosted Checkout, Hosted Session, Direct Payment, quy trình 3DS và các bước Onboarding. |
| **Chương 9** | 40-45 | Kiến trúc Thu vé Tự động AFC 5 Lớp | Phân tích 5 lớp AFC: Phương tiện thanh toán, Thiết bị, Trạm gom, Back-office và Central Clearing. |
| **Chương 10** | 46-51 | Mở rộng MPMS cho Giao thông | Thiết kế Module Tính giá vé (Fare), Quản lý thiết bị (Device), Ứng dụng đầu cuối và các API Transit. |
| **Chương 11** | 52-61 | Tổng quan Open-Loop Transit qua MPGS | So sánh chi tiết giữa Mastercard & Visa, Xe buýt & Metro, các mô hình PAYG, MTT, KFT. |
| **Chương 12** | 62-65 | Quản lý Nợ, FRR và SLL | Phân tích các kênh thu hồi nợ, cơ chế chia sẻ rủi ro tổn thất chuyến đi đầu tiên. |
| **Chương 13** | 66-98 | Luồng Thanh toán Mastercard Xe Buýt | Luồng Retail-like real-time, Deferred authorization, PAYG, MIDR, FRR và Zero debt recovery. |
| **Chương 14** | 99-131 | Luồng Thanh toán Visa Xe Buýt | Luồng Visa KFT real-time, KFT deferred, Visa MTT Bus, MIDR, SLL và Zero debt recovery. |
| **Chương 15** | 132-158 | Luồng Thanh toán Mastercard Metro | Luồng PAYG Metro, gom giao dịch tap-in/tap-out, MIDR, FRR và Zero debt recovery Metro. |
| **Chương 16** | 159-186 | Luồng Thanh toán Visa Metro | Luồng Visa MTT Metro, xác minh thẻ (Verify), gom giao dịch, SLL/FRR và Zero debt recovery Metro. |
| **Chương 17** | 187-194 | Kế hoạch Triển khai Metro | Backlog công việc mảng Fare, Transaction, Device và quy trình chứng nhận thiết bị (Certification). |
| **Chương 18** | 195 | Sinh trắc học trong Giao thông | Nội dung sơ khai (Placeholder), chưa có thiết kế chi tiết trong tài liệu gốc. |

---

# 3. DANH MỤC THUẬT NGỮ CHUYÊN NGÀNH QUỐC TẾ (GLOSSARY) *(Nguồn PDF: Trang 1-195)*

- **Hệ thống Quản lý Thanh toán Chấp nhận Thẻ (Merchant Payment Management System - MPMS):** Nền tảng phần mềm trung tâm điều phối giao dịch. *(Nguồn PDF: Trang 1, 10, 12)*
- **Dịch vụ Cổng Thanh toán Mastercard (Mastercard Payment Gateway Services - MPGS):** Cổng kết nối thanh toán quốc tế của Mastercard. *(Nguồn PDF: Trang 8, 34-39)*
- **Hệ thống Thu vé Tự động (Automated Fare Collection - AFC):** Hạ tầng công nghệ thu tiền vé giao thông công cộng. *(Nguồn PDF: Trang 40-45)*
- **Ngân hàng Thanh toán (Acquirer / Acquiring Bank):** Ngân hàng đại diện Merchant để thu tiền từ các Ngân hàng khác. *(Nguồn PDF: Trang 2-5)*
- **Ngân hàng Phát hành (Issuer / Issuing Bank):** Ngân hàng cấp thẻ cho người tiêu dùng và quản lý tài khoản thẻ. *(Nguồn PDF: Trang 2-5)*
- **Tổ chức Thẻ (Card Scheme / Network):** Đơn vị vận hành mạng lưới thanh toán (Mastercard, Visa, JCB, NAPAS). *(Nguồn PDF: Trang 2-5)*
- **Ủy quyền / Giữ tiền (Authorization):** Lệnh yêu cầu Ngân hàng phát hành kiểm tra và khóa số tiền trên thẻ. *(Nguồn PDF: Trang 4-5)*
- **Thu tiền Thực tế (Capture):** Lệnh xác nhận thu số tiền đã ủy quyền về cho Merchant. *(Nguồn PDF: Trang 4-5)*
- **Gạch nợ / Trao đổi Bù trừ (Clearing):** Quy trình gửi dữ liệu giao dịch chi tiết để tính toán nghĩa vụ tài chính giữa các bên. *(Nguồn PDF: Trang 5)*
- **Quyết toán / Chuyển tiền Ròng (Settlement):** Quy trình chuyển tiền thực sự giữa Ngân hàng phát hành, Tổ chức thẻ và Ngân hàng thanh toán. *(Nguồn PDF: Trang 5)*
- **Mã Đơn vị Thanh toán (Merchant ID - MID):** Mã số do Ngân hàng thanh toán cấp cho từng Merchant. *(Nguồn PDF: Trang 15, 16)*
- **Mã Thiết bị Đầu cuối (Terminal ID - TID):** Mã số định danh từng máy quẹt thẻ/cổng xoay. *(Nguồn PDF: Trang 15, 16)*
- **Mã Nhóm Ngành Nghề (Merchant Category Code - MCC):** Mã 4 chữ số định danh lĩnh vực kinh doanh. *(Nguồn PDF: Trang 16, 29)*
- **Số Thẻ Gốc (Primary Account Number - PAN / FPAN):** Dãy 16 số in trên thẻ, là dữ liệu nhạy cảm cần bảo vệ PCI DSS. *(Nguồn PDF: Trang 31, 191)*
- **Mã Định danh Tài khoản Thanh toán (Payment Account Reference - PAR):** Chuỗi mã định danh duy nhất nối giữa thẻ thật và các loại token. *(Nguồn PDF: Trang 31, 188)*
- **Thanh toán Theo Lượt đi (Pay As You Go - PAYG):** Quy trình gom nhiều chuyến đi rồi mới thu tiền của Mastercard. *(Nguồn PDF: Trang 57-58, 134-142)*
- **Giao dịch Di chuyển & Giao thông (Mobility & Transport Transaction - MTT):** Chuẩn thanh toán giao thông mở của Visa. *(Nguồn PDF: Trang 57, 59, 161-170)*
- **Giao dịch Biết trước Giá vé (Known Fare Transaction - KFT):** Chuẩn thanh toán khi biết trước giá vé của Visa. *(Nguồn PDF: Trang 54, 56, 101-110)*
- **Ủy quyền Trì hoãn (Deferred Authorization):** Cho phép hành khách qua cổng trước, gửi lệnh trừ tiền lên Ngân hàng sau. *(Nguồn PDF: Trang 73, 106)*
- **Danh sách Chặn (Deny List):** Danh sách các thẻ/tài khoản đang nợ tiền hoặc bị khóa, không cho phép đi xe. *(Nguồn PDF: Trang 48, 63, 188-189)*
- **Truy thu Nợ do Đơn vị Phát động (Merchant Initiated Debt Recovery - MIDR):** Quy trình thu tiền nợ chủ động từ Server. *(Nguồn PDF: Trang 62-65, 84, 118)*
- **Bồi hoàn Rủi ro Chuyến đầu (First Ride Risk - FRR):** Quy tắc bồi hoàn tổn thất chuyến đi đầu tiên của Mastercard. *(Nguồn PDF: Trang 65, 90, 149)*
- **Hạn mức Chia sẻ Trách nhiệm (Shared Liability Limit - SLL):** Cơ chế chia sẻ rủi ro tài chính của Visa. *(Nguồn PDF: Trang 65, 123, 177)*

---

# 4. TÓM TẮT CHI TIẾT TỪNG CHƯƠNG

## Chương 1: Mô Hình Thanh Toán Thẻ 4 Bên *(Nguồn PDF: Trang 1-5)*
- **Tóm tắt:** Giải thích kiến trúc thanh toán 4 bên truyền thống bao gồm Chủ thẻ (Cardholder), Đơn vị chấp nhận (Merchant), Ngân hàng thanh toán (Acquirer) và Ngân hàng phát hành (Issuer).
- **Điểm quan trọng:** Phân tách rõ 3 bước: Authorization (Trang 4) -> Clearing (Trang 5) -> Settlement (Trang 5).

## Chương 2: Luồng Thanh Toán & Vai Trò MPMS *(Nguồn PDF: Trang 6-10)*
- **Tóm tắt:** Phân tích sự khác biệt giữa quẹt thẻ POS tại siêu thị và mua hàng E-commerce. Chỉ ra rằng nếu không có MPMS (Trang 10), các doanh nghiệp có nhiều nhánh/tuyến đường sẽ bị rối loạn trong việc quản lý tập trung dữ liệu và kết nối đa cổng.

## Chương 3: Tổng Quan Các Module MPMS *(Nguồn PDF: Trang 11-13)*
- **Tóm tắt:** Giới thiệu sơ đồ 9 module chính của MPMS (Trang 12) bao gồm: Quản lý Merchant/Service/Terminal, Quản lý Tài khoản, Loyalty, Điều phối Giao dịch, Quản lý Rủi ro, Kết nối Thanh toán, Xử lý Tài chính, Nhật ký Lịch sử và Báo cáo.

## Chương 4: Merchant Management Modules *(Nguồn PDF: Trang 14-18)*
- **Tóm tắt:** Chi tiết cách quản lý thông tin cấu hình Merchant, phân quyền người dùng theo vai trò (RBAC), tạo các chính sách khuyến mại và tích điểm (Loyalty - Trang 18).

## Chương 5: Transaction Management Modules *(Nguồn PDF: Trang 19-21)*
- **Tóm tắt:** Mô tả đường đi của một giao dịch thời gian thực qua Bộ điều phối (Processing), qua Engine Rủi ro (Risk Check - Trang 20) và qua Adapter kết nối Cổng thanh toán (Payment Connector).

## Chương 6: Operation Management Modules *(Nguồn PDF: Trang 22-24)*
- **Tóm tắt:** Mô tả luồng xử lý sau giao dịch: Ghi sổ nhật ký kế toán, đọc file đối soát từ Ngân hàng (Reconciliation file - Trang 23), tính toán phí dịch vụ và tạo báo cáo doanh thu.

## Chương 7: Transaction Processing Functions *(Nguồn PDF: Trang 25-33)*
- **Tóm tắt:** Đi sâu vào bộ quy tắc định tuyến giao dịch (Routing logic - Trang 29), kiểm tra danh sách đen/trắng (Black/White list - Trang 30), giới hạn tần suất quẹt (Velocity rules) và tích hợp Kho lưu trữ mã hóa (Token Vault / KMS - Trang 31).

## Chương 8: MPGS E-commerce *(Nguồn PDF: Trang 34-39)*
- **Tóm tắt:** So sánh 3 mô hình tích hợp MPGS cho Web/App (Trang 35):
  1. *Hosted Checkout:* Chuyển khách sang trang thanh toán do MPGS dựng (An toàn PCI cao nhất).
  2. *Hosted Session:* Form nhập thẻ trên Web/App của Merchant nhưng truyền số thẻ thẳng về MPGS.
  3. *Direct Payment:* Merchant tự thu thập số thẻ rồi gọi API backend (Yêu cầu chứng nhận PCI DSS nghiêm ngặt).

## Chương 9: AFC 5 Lớp *(Nguồn PDF: Trang 40-45)*
- **Tóm tắt:** Phân tích mô hình tiêu chuẩn 5 lớp của Hệ thống Thu vé Tự động (AFC - Trang 41) trong giao thông công cộng và ánh xạ các lớp này vào hệ thống phần mềm MPMS (Trang 45).

## Chương 10: Phát Triển MPMS Cho Giao Thông *(Nguồn PDF: Trang 46-51)*
- **Tóm tắt:** Hướng dẫn mở rộng MPMS để xử lý thêm các bài toán mảng Transit: Động cơ tính giá vé (Fare Engine - Trang 48), Quản lý thiết bị đầu cuối (Device Management - Trang 49), và ứng dụng soát vé cho nhân viên (Inspector App - Trang 50).

## Chương 11: Tổng Quan Open-Loop Transit qua MPGS *(Nguồn PDF: Trang 52-61)*
- **Tóm tắt:** Tổng hợp các quy chuẩn thanh toán thẻ ngân hàng mở (Open-loop) trên xe buýt và tàu điện ngầm theo tiêu chuẩn của Mastercard và Visa.

## Chương 12: Quản Lý Nợ, FRR và SLL *(Nguồn PDF: Trang 62-65)*
- **Tóm tắt:** Trình bày nguyên lý xử lý khi hành khách không trả được tiền vé: Tạo hồ sơ nợ (Debt - Trang 63), đưa vào Danh sách chặn (Deny List), kích hoạt quy trình truy thu (Debt Recovery - Trang 64) và đòi bồi hoàn rủi ro (FRR/SLL Claim - Trang 65).

## Chương 13: Luồng Thanh Toán Mastercard Xe Buýt *(Nguồn PDF: Trang 66-98)*
- **Tóm tắt:** Trình bày chi tiết từng bước (Step-by-step Sequence Diagram) cho các luồng thanh toán xe buýt của Mastercard (Retail-like real-time trang 68, Deferred trang 73, PAYG trang 78, MIDR trang 84, FRR trang 90, Zero debt trang 93).

## Chương 14: Luồng Thanh Toán Visa Xe Buýt *(Nguồn PDF: Trang 99-131)*
- **Tóm tắt:** Chi tiết các luồng thanh toán Visa Known Fare Transaction (KFT real-time trang 101, KFT deferred trang 106, MTT Bus trang 111, MIDR trang 118, SLL trang 123, Zero debt trang 126).

## Chương 15: Luồng Thanh Toán Mastercard Metro *(Nguồn PDF: Trang 132-158)*
- **Tóm tắt:** Phân tích luồng Gom giao dịch Pay As You Go (PAYG Metro trang 134) khi quẹt vào (Tap-in) và quẹt ra (Tap-out) tại cổng xoay Metro của Mastercard (MIDR trang 143, FRR trang 149, Zero debt Metro trang 152).

## Chương 16: Luồng Thanh Toán Visa Metro *(Nguồn PDF: Trang 159-186)*
- **Tóm tắt:** Phân tích luồng Visa MTT áp dụng cho cổng xoay Metro (Trang 161), bao gồm lệnh xác minh thẻ (VERIFY) tại lượt quẹt đầu tiên (MIDR trang 171, SLL/FRR trang 177, Zero debt Metro trang 180).

## Chương 17: Kế Hoạch Triển Khai Metro *(Nguồn PDF: Trang 187-194)*
- **Tóm tắt:** Lập danh mục công việc (Backlog) chi tiết cần phát triển cho mảng Fare (Trang 188), Transaction (Trang 191), Device (Trang 193) và quy trình chứng nhận thiết bị EMV L1/L2/L3 với Ngân hàng/Mastercard (Trang 194).

## Chương 18: Biometric for Transit *(Nguồn PDF: Trang 195)*
- **Tóm tắt:** Định hướng tích hợp Nhận diện khuôn mặt (FaceID) hoặc Vân tay trong tương lai (Trang tài liệu mở).

---

# 5. MA TRẬN SO SÁNH CÁC MÔ HÌNH THANH TOÁN GIAO THÔNG *(Nguồn PDF: Trang 52-61, 66-186)*

```mermaid
flowchart TD
    subgraph MC[Mastercard Models - Trang 54-58 PDF]
        MC1[Retail-Like Acceptance<br/>Trực tiếp như bán lẻ - Trang 55 PDF]
        MC2[Pay As You Go - PAYG<br/>Gom chuyến thu tiền sau - Trang 58 PDF]
    end

    subgraph VISA[Visa Models - Trang 54-59 PDF]
        V1[Known Fare Transaction - KFT<br/>Biết trước giá vé - Trang 56 PDF]
        V2[Mobility & Transport Transaction - MTT<br/>Xác minh & Gom giao dịch - Trang 59 PDF]
    end
```

| Tiêu chí so sánh | Mastercard PAYG (Metro) | Visa MTT (Metro) | Mastercard Retail-Like (Bus) | Visa KFT (Bus) |
|---|---|---|---|---|
| **Vị trí PDF gốc** | Trang 60, 134-142 | Trang 61, 161-170 | Trang 55, 68-77 | Trang 56, 101-110 |
| **Thời điểm tính vé** | Tính khi quẹt ra (Tap-out). | Tính khi quẹt ra (Tap-out). | Ngay khi quẹt lên xe (Tap-on). | Ngay khi quẹt lên xe (Tap-on). |
| **Xử lý tại Tap-in** | Giữ tiền danh nghĩa (Nominal Auth). | Gọi lệnh Xác minh thẻ (VERIFY). | Ủy quyền trực tiếp tiền vé (Authorize). | Ủy quyền trực tiếp tiền vé (Authorize). |
| **Tốc độ xử lý cổng** | Offline/Local check < 300ms. | Offline/Local check < 300ms. | Online (0.5-1s) hoặc Deferred. | Online (0.5-1s) hoặc Deferred. |
| **Cơ chế gom tiền** | Gom nhiều chuyến trong 1-14 ngày. | Gom nhiều chuyến trong chu kỳ. | Không gom (Thu theo lượt). | Không gom (Thu theo lượt). |
| **Chính sách rủi ro** | Hỗ trợ bồi hoàn FRR. | Hỗ trợ chia sẻ rủi ro SLL. | Theo quy tắc bán lẻ chuẩn. | Theo quy tắc bán lẻ chuẩn. |

---

# 6. PHÂN TÍCH RỦI RO KIẾN TRÚC & LỖ HỔNG CẦN KHẮC PHỤC (GAP ANALYSIS) *(Nguồn PDF: Trang 187-194)*

Trong tài liệu gốc 195 trang, một số điểm kỹ thuật vẫn ở dạng **Khái niệm (Concept)** và cần đội ngũ phát triển chuẩn hóa trước khi lập trình:

1. **Rủi ro lộ Dữ liệu Thẻ (PCI DSS Scope Leakage):** *(Nguồn PDF: Trang 31, 191)*
   - *Hiện trạng tài liệu:* Chưa tách biệt rạch ròi giữa Môi trường lưu dữ liệu thẻ (CDE) và Cơ sở dữ liệu nghiệp vụ vé (Fare Database).
   - *Khắc phục:* Bắt buộc tách CDE thành một Dịch vụ cô lập (Isolated Service), chỉ lưu Token, PAR và Masked PAN ở Cơ sở dữ liệu chính.
2. **Nguy cơ Nghẽn Cổng xoay Metro (Latency Bottleneck):** *(Nguồn PDF: Trang 40, 134)*
   - *Hiện trạng tài liệu:* Có các sequence diagram thể hiện việc gọi API hỏi Server ngay tại lượt quẹt vào (Tap-in).
   - *Khắc phục:* Cổng xoay Metro bắt buộc phải đưa ra quyết định dựa trên **Dữ liệu local tại trạm (CDA chip, Deny list local)** để đảm bảo độ trễ dưới 300ms.
3. **Thiếu Cơ chế Xử lý Trùng lặp (Idempotency Control):** *(Nguồn PDF: Trang 28, 192)*
   - *Hiện trạng tài liệu:* Chưa quy định rõ chuẩn tạo `Idempotency Key` cho các máy quẹt thẻ Validator khi bị mất kết nối mạng rồi phát lại (Store-and-Forward).
   - *Khắc phục:* Bổ sung chuẩn tạo Key gồm `Device_ID + Monotonic_Sequence_Number + Tap_Timestamp`.

---

# 7. HƯỚNG DẪN CHUYỂN HÓA THÀNH TÀI LIỆU THI CÔNG (BRD / SRS / SPEC) *(Nguồn PDF: Trang 187-194)*

```mermaid
flowchart LR
    PDF[Tài liệu Solution PDF<br/>195 Trang Concept] --> BRD[1. Lập Yêu cầu Nghiệp vụ<br/>BRD Document]
    BRD --> SRS[2. Lập Yêu cầu Phần mềm<br/>SRS Specification]
    SRS --> ARCH[3. Lập Thiết kế Kiến trúc<br/>Architecture & Data Spec]
    ARCH --> DEV[4. Lập trình & Chứng nhận<br/>Dev & EMV Certification]
```

### Các công việc cụ thể cho từng bước:
- **Bước 1 (Lập BRD - Nguồn PDF: Trang 187):** Chốt rõ với Khách hàng/Nhà xe về: Ai là Merchant sở hữu MID? Ai chịu rủi ro bồi hoàn nợ? Quy định phạt khi quên quẹt ra (Missing tap-out) là bao nhiêu tiền?
- **Bước 2 (Lập SRS - Nguồn PDF: Trang 188-193):** Định nghĩa chính xác tất cả các Mã phản hồi (Response Codes), Trạng thái giao dịch (Transaction State Machine) và Mã lỗi (Canonical Error Codes).
- **Bước 3 (Thiết kế Kiến trúc - Nguồn PDF: Trang 191-192):** Thiết kế chi tiết Bảng dữ liệu (Database Schema), Chuẩn API Contract (OpenAPI/Swagger), và Cấu hình hạ tầng bảo mật HSM/KMS.
- **Bước 4 (Chứng nhận & Lập trình - Nguồn PDF: Trang 194):** Xây dựng hệ thống, thực hiện kiểm thử tự động (Unit Test, Integration Test) và đăng ký lịch kiểm thử chứng nhận thiết bị EMV L1/L2/L3 với Ngân hàng thanh toán và Mastercard/Visa.

---
