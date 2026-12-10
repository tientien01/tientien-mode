# Developer user-story map

Source: supplied by the user, 2026-12-10. Stories are kept verbatim (in
Vietnamese). `SPEC.md` R49 traces each group to a work type (W1–W8,
R47) and marks what is served today; that table is the authority for the
mapping, and v0.5 evals draw their scenarios from this file. The "Type"
line under each group repeats R49 for convenience; when they disagree,
`SPEC.md` wins.

Format: As a [Developer], I want to [Action], so that [Expected outcome].
16 groups, 162 stories.

## Nhóm A — Project Initialization & Setup

Bắt đầu một dự án phần mềm từ con số 0.
Type: W3 → W1; US-010 W6. Situation: S1.

| ID | User Story |
|---|---|
| US-001 | Là developer, tôi muốn khởi tạo một project mới từ đầu để xây dựng một sản phẩm phần mềm. |
| US-002 | Tôi muốn lựa chọn tech stack phù hợp với yêu cầu dự án. |
| US-003 | Tôi muốn thiết lập cấu trúc thư mục và kiến trúc ban đầu. |
| US-004 | Tôi muốn cấu hình package manager và dependency management. |
| US-005 | Tôi muốn thiết lập môi trường development local. |
| US-006 | Tôi muốn cấu hình Docker và Docker Compose cho dự án. |
| US-007 | Tôi muốn thiết lập Git repository và branching strategy. |
| US-008 | Tôi muốn cấu hình linting, formatting và pre-commit hooks. |
| US-009 | Tôi muốn thiết lập CI/CD pipeline ban đầu. |
| US-010 | Tôi muốn tạo tài liệu README, CONTRIBUTING và DEVELOPMENT GUIDE. |

## Nhóm B — Codebase Understanding & Exploration

Hiểu một codebase có sẵn, đặc biệt khi tham gia một dự án mới.
Type: W2; US-022 W6. Situation: S2, S7, S13.

| ID | User Story |
|---|---|
| US-011 | Tôi muốn hiểu tổng quan về một codebase xa lạ. |
| US-012 | Tôi muốn xác định entry point và luồng thực thi chính của ứng dụng. |
| US-013 | Tôi muốn hiểu cấu trúc thư mục và trách nhiệm của từng module. |
| US-014 | Tôi muốn truy vết một feature từ frontend đến backend. |
| US-015 | Tôi muốn hiểu quan hệ phụ thuộc giữa các module. |
| US-016 | Tôi muốn hiểu database schema và quan hệ giữa các bảng. |
| US-017 | Tôi muốn tìm hiểu cách các API endpoint hoạt động. |
| US-018 | Tôi muốn hiểu một đoạn code phức tạp hoặc legacy code. |
| US-019 | Tôi muốn tìm nơi một function, class hoặc variable được sử dụng. |
| US-020 | Tôi muốn xác định những thành phần nào có thể bị ảnh hưởng khi sửa code. |
| US-021 | Tôi muốn hiểu các architectural decisions đã được đưa ra trước đó. |
| US-022 | Tôi muốn tạo documentation hoặc architecture map từ codebase hiện có. |

## Nhóm C — Requirement Analysis & Planning

Chuyển đổi ý tưởng thành những công việc có thể triển khai.
Type: W1 clarify / specify / plan / tasks; US-028 W3. Situation: S1, S4, S5.

| ID | User Story |
|---|---|
| US-023 | Tôi muốn chuyển yêu cầu của khách hàng thành technical requirements. |
| US-024 | Tôi muốn phân tích một feature request trước khi triển khai. |
| US-025 | Tôi muốn xác định các trường hợp sử dụng (use cases). |
| US-026 | Tôi muốn viết user stories và acceptance criteria. |
| US-027 | Tôi muốn phân rã một feature lớn thành những task nhỏ. |
| US-028 | Tôi muốn ước lượng độ phức tạp và effort của một task. |
| US-029 | Tôi muốn xác định các dependency giữa những task. |
| US-030 | Tôi muốn phát hiện requirement còn thiếu hoặc mâu thuẫn. |
| US-031 | Tôi muốn xác định edge cases trước khi bắt đầu coding. |
| US-032 | Tôi muốn tạo implementation plan trước khi thay đổi code. |

## Nhóm D — Architecture & System Design

Thiết kế hệ thống và đưa ra các quyết định kỹ thuật.
Type: W3. Situation: S15.

| ID | User Story |
|---|---|
| US-033 | Tôi muốn thiết kế kiến trúc tổng thể cho một hệ thống mới. |
| US-034 | Tôi muốn lựa chọn giữa monolithic và microservices architecture. |
| US-035 | Tôi muốn thiết kế RESTful API hoặc GraphQL API. |
| US-036 | Tôi muốn thiết kế database schema. |
| US-037 | Tôi muốn lựa chọn SQL hoặc NoSQL. |
| US-038 | Tôi muốn thiết kế authentication và authorization. |
| US-039 | Tôi muốn thiết kế caching strategy. |
| US-040 | Tôi muốn thiết kế asynchronous processing và message queues. |
| US-041 | Tôi muốn đánh giá scalability và performance của kiến trúc. |
| US-042 | Tôi muốn đánh giá trade-offs giữa nhiều giải pháp kỹ thuật. |
| US-043 | Tôi muốn ghi lại các quyết định kiến trúc bằng ADR. |

## Nhóm E — Feature Development & Implementation

Triển khai các chức năng của sản phẩm.
Type: W1. Situation: S4, S5.

| ID | User Story |
|---|---|
| US-044 | Tôi muốn phát triển một feature hoàn chỉnh từ requirement đến implementation. |
| US-045 | Tôi muốn phát triển một API endpoint mới. |
| US-046 | Tôi muốn xây dựng một frontend component. |
| US-047 | Tôi muốn tích hợp frontend với backend. |
| US-048 | Tôi muốn tích hợp một third-party API. |
| US-049 | Tôi muốn tích hợp một SDK hoặc external service. |
| US-050 | Tôi muốn triển khai business logic phức tạp. |
| US-051 | Tôi muốn xây dựng background jobs hoặc scheduled tasks. |
| US-052 | Tôi muốn triển khai event-driven workflows. |
| US-053 | Tôi muốn thêm một module mới mà không ảnh hưởng đến module hiện tại. |
| US-054 | Tôi muốn triển khai một feature theo từng giai đoạn nhỏ. |

## Nhóm F — Debugging & Troubleshooting

Điều tra và giải quyết lỗi.
Type: W4 → W1. Situation: S3, S16.

| ID | User Story |
|---|---|
| US-055 | Tôi muốn xác định nguyên nhân của một bug. |
| US-056 | Tôi muốn tái hiện một lỗi từ bug report. |
| US-057 | Tôi muốn phân tích stack trace và error logs. |
| US-058 | Tôi muốn debug một lỗi xảy ra trong runtime. |
| US-059 | Tôi muốn tìm nguyên nhân của một lỗi liên quan đến database. |
| US-060 | Tôi muốn điều tra lỗi giữa các service. |
| US-061 | Tôi muốn xử lý một flaky test. |
| US-062 | Tôi muốn xác định nguyên nhân của memory leak. |
| US-063 | Tôi muốn tìm nguyên nhân của performance bottleneck. |
| US-064 | Tôi muốn sửa bug mà không gây regression. |
| US-065 | Tôi muốn điều tra một incident trong production. |

## Nhóm G — Testing & Quality Assurance

Đảm bảo chất lượng phần mềm.
Type: W1 (tests only); US-071, US-074 W5. Situation: S21.

| ID | User Story |
|---|---|
| US-066 | Tôi muốn viết unit tests cho một function hoặc module. |
| US-067 | Tôi muốn viết integration tests. |
| US-068 | Tôi muốn viết end-to-end tests. |
| US-069 | Tôi muốn tạo test cases từ acceptance criteria. |
| US-070 | Tôi muốn tăng test coverage cho codebase. |
| US-071 | Tôi muốn phát hiện những trường hợp chưa được kiểm thử. |
| US-072 | Tôi muốn tạo mock và fixtures cho testing. |
| US-073 | Tôi muốn chạy regression tests sau khi thay đổi code. |
| US-074 | Tôi muốn đánh giá chất lượng và độ tin cậy của test suite. |
| US-075 | Tôi muốn tự động hóa quy trình kiểm thử trong CI/CD. |

## Nhóm H — Code Review & Refactoring

Cải thiện chất lượng và khả năng bảo trì code.
Type: W5; refactor W1 (preserving). Situation: S6, S8, S17.

| ID | User Story |
|---|---|
| US-076 | Tôi muốn review một Pull Request. |
| US-077 | Tôi muốn phát hiện code smells. |
| US-078 | Tôi muốn phát hiện duplicated code. |
| US-079 | Tôi muốn refactor một module phức tạp. |
| US-080 | Tôi muốn giảm coupling giữa các module. |
| US-081 | Tôi muốn cải thiện readability và maintainability. |
| US-082 | Tôi muốn kiểm tra code có tuân thủ coding conventions không. |
| US-083 | Tôi muốn đánh giá tác động của một thay đổi lớn. |
| US-084 | Tôi muốn phát hiện breaking changes. |
| US-085 | Tôi muốn cải thiện technical debt mà không làm thay đổi behavior. |

## Nhóm I — Documentation & Knowledge Management

Quản lý tri thức kỹ thuật của dự án.
Type: W6; US-092–093 W2. Situation: S18.

| ID | User Story |
|---|---|
| US-086 | Tôi muốn tạo documentation cho một module. |
| US-087 | Tôi muốn cập nhật documentation khi code thay đổi. |
| US-088 | Tôi muốn tạo API documentation. |
| US-089 | Tôi muốn tạo sequence diagram cho một workflow. |
| US-090 | Tôi muốn tạo architecture diagram. |
| US-091 | Tôi muốn xây dựng knowledge base cho một codebase. |
| US-092 | Tôi muốn tìm kiếm thông tin trong các tài liệu kỹ thuật. |
| US-093 | Tôi muốn truy xuất lý do một quyết định kỹ thuật đã được đưa ra. |
| US-094 | Tôi muốn tạo onboarding guide cho developer mới. |

## Nhóm J — Git & Collaboration

Làm việc với Git và cộng tác trong team.
Type: W1 finish; US-101 W2; US-102 W4; US-103 team mode. Situation: none yet.

| ID | User Story |
|---|---|
| US-095 | Tôi muốn tạo branch cho một feature mới. |
| US-096 | Tôi muốn tạo commit message theo convention. |
| US-097 | Tôi muốn giải quyết Git merge conflicts. |
| US-098 | Tôi muốn tạo Pull Request có đầy đủ context. |
| US-099 | Tôi muốn review và phản hồi comment trên Pull Request. |
| US-100 | Tôi muốn đồng bộ branch với main branch. |
| US-101 | Tôi muốn tìm hiểu lịch sử thay đổi của một file. |
| US-102 | Tôi muốn xác định commit gây ra một regression. |
| US-103 | Tôi muốn phối hợp nhiều developer hoặc AI agent trên cùng một task. |

## Nhóm K — DevOps, Deployment & Infrastructure

Đưa ứng dụng lên môi trường thực tế.
Type: W7. Situation: S19.

| ID | User Story |
|---|---|
| US-104 | Tôi muốn triển khai ứng dụng lên một cloud provider. |
| US-105 | Tôi muốn cấu hình môi trường development, staging và production. |
| US-106 | Tôi muốn thiết lập Docker deployment. |
| US-107 | Tôi muốn triển khai ứng dụng bằng Kubernetes. |
| US-108 | Tôi muốn cấu hình CI/CD deployment pipeline. |
| US-109 | Tôi muốn quản lý environment variables và secrets. |
| US-110 | Tôi muốn thiết lập database migrations. |
| US-111 | Tôi muốn thực hiện rollback khi deployment thất bại. |
| US-112 | Tôi muốn thiết lập logging, monitoring và alerting. |
| US-113 | Tôi muốn kiểm tra trạng thái của production deployment. |

## Nhóm L — Security & Reliability

Đảm bảo hệ thống an toàn và đáng tin cậy.
Type: W5; US-120 W3; US-121 W7. Situation: S17.

| ID | User Story |
|---|---|
| US-114 | Tôi muốn kiểm tra các lỗ hổng bảo mật trong code. |
| US-115 | Tôi muốn phát hiện dependency có vulnerability. |
| US-116 | Tôi muốn kiểm tra authentication và authorization. |
| US-117 | Tôi muốn phát hiện các trường hợp SQL injection hoặc XSS. |
| US-118 | Tôi muốn kiểm tra việc xử lý sensitive data. |
| US-119 | Tôi muốn đánh giá API security. |
| US-120 | Tôi muốn thiết kế rate limiting và abuse prevention. |
| US-121 | Tôi muốn kiểm tra backup và disaster recovery. |
| US-122 | Tôi muốn đánh giá khả năng chịu lỗi của hệ thống. |

## Nhóm M — Performance & Optimization

Tối ưu hóa hiệu suất phần mềm.
Type: W8; US-128 W4. Situation: S9.

| ID | User Story |
|---|---|
| US-123 | Tôi muốn đo performance của một API. |
| US-124 | Tôi muốn giảm latency của một endpoint. |
| US-125 | Tôi muốn tối ưu database queries. |
| US-126 | Tôi muốn giảm memory consumption. |
| US-127 | Tôi muốn tối ưu frontend loading time. |
| US-128 | Tôi muốn tìm bottleneck trong hệ thống. |
| US-129 | Tôi muốn thực hiện load testing. |
| US-130 | Tôi muốn tối ưu resource utilization. |
| US-131 | Tôi muốn đánh giá hiệu quả của một optimization. |

## Nhóm N — Migration & Maintenance

Thay đổi hệ thống hiện có mà không làm gián đoạn hoạt động.
Type: W1 (preserving) + compatibility check; US-135 W7. Situation: S20.

| ID | User Story |
|---|---|
| US-132 | Tôi muốn nâng cấp một dependency lên phiên bản mới. |
| US-133 | Tôi muốn migrate từ framework này sang framework khác. |
| US-134 | Tôi muốn chuyển đổi database schema. |
| US-135 | Tôi muốn migrate dữ liệu giữa hai hệ thống. |
| US-136 | Tôi muốn loại bỏ một deprecated API. |
| US-137 | Tôi muốn thay thế một thư viện không còn được duy trì. |
| US-138 | Tôi muốn chia nhỏ một monolithic module. |
| US-139 | Tôi muốn bảo trì một hệ thống legacy. |
| US-140 | Tôi muốn kiểm tra compatibility sau khi nâng cấp. |

## Nhóm O — Learning & Developer Productivity

Học công nghệ mới và nâng cao năng suất làm việc.
Type: W2; US-144 W3; US-146–148 W1. Situation: S7.

| ID | User Story |
|---|---|
| US-141 | Tôi muốn học một framework mới thông qua codebase thực tế. |
| US-142 | Tôi muốn hiểu một công nghệ thông qua ví dụ code. |
| US-143 | Tôi muốn tìm hiểu một thư viện và cách sử dụng nó. |
| US-144 | Tôi muốn so sánh hai framework hoặc công nghệ. |
| US-145 | Tôi muốn tìm hiểu một best practice trong ngành. |
| US-146 | Tôi muốn chuyển một đoạn code từ ngôn ngữ này sang ngôn ngữ khác. |
| US-147 | Tôi muốn tự động hóa những công việc coding lặp đi lặp lại. |
| US-148 | Tôi muốn tạo reusable templates cho những dự án tương lai. |
| US-149 | Tôi muốn nhận feedback để cải thiện kỹ năng coding. |

## Nhóm P — AI-assisted & Agentic Development

Phối hợp với AI để thực hiện những công việc phát triển phần mềm phức tạp.
Type: not a work type; these are the gates every type passes through.
Situation: all.

| ID | User Story |
|---|---|
| US-150 | Tôi muốn AI phân tích task trước khi bắt đầu coding. |
| US-151 | Tôi muốn AI hỏi lại khi requirement chưa rõ ràng. |
| US-152 | Tôi muốn AI lập kế hoạch triển khai trước khi sửa code. |
| US-153 | Tôi muốn AI thực hiện task theo từng bước có kiểm soát. |
| US-154 | Tôi muốn AI sử dụng những skill phù hợp với từng loại task. |
| US-155 | Tôi muốn AI tự lựa chọn tool hoặc plugin phù hợp. |
| US-156 | Tôi muốn AI phối hợp nhiều agent cho một task lớn. |
| US-157 | Tôi muốn AI ghi nhớ context và quyết định của dự án. |
| US-158 | Tôi muốn AI kiểm tra lại kết quả sau khi hoàn thành task. |
| US-159 | Tôi muốn AI phát hiện khi nó đang đi sai hướng. |
| US-160 | Tôi muốn AI báo cáo những thay đổi đã thực hiện và những vấn đề còn tồn tại. |
| US-161 | Tôi muốn kiểm soát những hành động nguy hiểm trước khi AI thực thi. |
| US-162 | Tôi muốn tiếp tục một task đang dang dở mà không phải cung cấp lại toàn bộ context. |
