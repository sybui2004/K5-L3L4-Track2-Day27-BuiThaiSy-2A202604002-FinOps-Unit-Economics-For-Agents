# Bài làm Ngày 27 · FinOps

Họ tên: Bùi Thái Sỹ
Mã sinh viên: 2A202604002

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.
>
> Số liệu lấy từ `outputs/` (output của từng bài), `outputs/extra_calcs.txt` (các phép tính phụ), `showback.md`, `pareto.csv` và `pareto.png`.

## Bài 1 · Unit economics

1. **Per call**, B (Haiku) chỉ tốn $0.00050, còn A (Sonnet) tốn $0.01000, tức B **rẻ hơn 20 lần**. Nhưng **per resolved ticket** thì ngược lại: B tốn $0.6486, A tốn $0.1652, tức B **đắt hơn khoảng 3.9 lần**. Trong tổng $45.40 của 100 ticket B, phần human escalation chiếm $45.00 (**99.1%**): 30 ticket không giải quyết được, mỗi ticket $1.50. Cost model và tool của B mỗi loại chỉ $0.20 (0.4%).
2. Gọi chi phí escalation là H. Tổng cost model và tool cho 100 ticket là $3.20 với A và $0.40 với B. Điều kiện hoà vốn là `(3.20 + 8H)/92 = (0.40 + 30H)/70`, giải ra **H ≈ $0.085/ticket**. Kiểm lại bằng `build_scenario(human_cost_usd=0.0851)`: cả hai đều ra $0.04218/resolved. Khi H > $0.085, A (Sonnet) rẻ hơn per resolved ticket. Chi phí một nhân viên xử lý ticket thực tế (cỡ $1–5) lớn hơn nhiều, nên kết luận chọn A khá chắc chắn.
3. "Requests served" và "per token" chỉ đo đầu vào, không đo kết quả. Model rẻ per token có thể phải gọi nhiều lần hơn (B cần 4 call so với 3 call của A) và giải quyết ít ticket hơn (70% so với 92%). Phần thất bại đó chuyển thành retry, escalation sang người, và khách hàng không hài lòng, mà các chi phí này không nằm trên hoá đơn LLM. Đơn vị đúng là **cost per resolved ticket**, vì nó gộp đủ model, tool và người, rồi chia cho giá trị thực sự tạo ra. Ngoài ra, "requests served" còn tăng lên khi agent retry nhiều, nên một con số đáng lo lại trông như dấu hiệu tốt.

## Bài 2 · Visibility & attribution

1. Tenant tốn nhất là **acme với $0.1320 (40.8%)**, tiếp theo là lawfirm $0.1160 (35.8%) và startup_x $0.0487 (15.1%). Nhóm `(untagged)` có $0.0270 (8.3%). Khoảng cách giữa acme và lawfirm chỉ $0.016, nhỏ hơn phần untagged, nên nếu phần untagged thực ra thuộc lawfirm thì thứ hạng có thể đảo. Vì vậy câu trả lời cho CFO phải kèm sai số: "acme đứng đầu, với điều kiện 8.3% spend chưa gắn được tenant". Theo feature, untagged chiếm $0.0180 (5.6%). Tỉ lệ spend prod thiếu tag bắt buộc là **5.8%** (req-007 thiếu `user_id`, req-008 thiếu `feature`).
2. Luật đề xuất ở gateway, cho môi trường prod:
   - Request thiếu `user_id`, `feature` hoặc `model` thì **từ chối với lỗi 400**, kèm thông báo tag nào bị thiếu.
   - Tag nào suy ra được thì gateway tự điền từ API key hoặc virtual key: tenant lấy từ `team_id` của key, feature lấy từ metadata mặc định của key. Nhờ vậy client hợp lệ cũ không bị chặn nhầm.
   - Triển khai theo hai pha: chạy **chế độ log-only/warn** 1–2 tuần để đo `untagged_share` theo từng key, báo cho các đội liên quan, rồi mới bật **enforce**.
   - Job hệ thống hoặc batch dùng một `user_id` dịch vụ cố định (ví dụ `svc:<job>`) thay vì để trống.
   - Dev/staging chỉ cảnh báo, không chặn.
3. Nên **bắt đầu bằng showback**. Dữ liệu vẫn còn 5.8% untagged, tenant phải suy từ `team_id`, và chưa có thoả thuận về cách chia chi phí dùng chung (system prompt, eval, cache). Tính tiền thật trên dữ liệu như vậy sẽ gây tranh cãi. **Rủi ro** của showback là không có hậu quả tài chính, nên các tenant và đội sản phẩm dễ bỏ qua báo cáo và không đổi hành vi. Cách giảm rủi ro: gắn showback với budget alert theo tenant và đặt mốc thời gian chuyển sang chargeback khi untagged dưới khoảng 1%.

## Bài 3 · Routing & cascade theo Pareto

1. Với gate 90%, ngưỡng được chọn là **0.6**: resolution 90.5%, escalate 17.4%, **$0.00199/resolved**. Gọi thẳng Sonnet tốn $0.00819/resolved (resolution 98.3%), nên mức **tiết kiệm là 75.6%**. Cần lưu ý ngưỡng 0.6 chỉ vượt gate 0.5 điểm phần trăm, nên biên an toàn mỏng (xem câu 4).
2. Khi `human_cost_usd=1.5`, ngưỡng tối ưu (vẫn với gate 90%) **dời từ 0.6 lên 1.0**, tức escalate tất cả: $0.03454/resolved. Ngưỡng 0.6 giờ tốn $0.15945/resolved, gấp khoảng 4.6 lần. Hơn nữa, **gọi thẳng Sonnet ($0.03413) còn rẻ hơn mọi ngưỡng cascade**. Lý do: mỗi ticket thất bại tốn $1.50, gấp khoảng 180 lần cost một call Sonnet (~$0.008), nên mỗi điểm phần trăm resolution đáng giá hơn rất nhiều so với phần tiết kiệm từ model. Hàm mục tiêu chuyển từ "giảm tiền model" sang "tối đa resolution". Kết luận: ngưỡng tối ưu phụ thuộc vào giả định chi phí escalation, nên phải chọn lại mỗi khi giả định đó thay đổi.
3. Ở **ngưỡng 1.0**, cascade tốn $0.00860/resolved, đắt hơn Sonnet-only $0.00819. Ở ngưỡng này 100% ticket bị escalate, nên mỗi ticket **trả cả hai lần call**: một call Haiku vô ích, rồi đến Sonnet. Tổng cost $8.4493 so với $8.0470, phần chênh $0.4023 đúng bằng cost Haiku bị lãng phí, trong khi resolution vẫn bằng hệt Sonnet-only (98.3%). Nói chung, cascade chỉ có lợi khi phần tiết kiệm trên các ticket Haiku tự xử lý lớn hơn cost Haiku bị lãng phí trên các ticket phải escalate. Khi tỉ lệ escalate tiến tới 100%, điều kiện này không còn đúng. Trong bảng quét (`outputs/ex03_cascade.txt`), ngưỡng 1.0 được đánh dấu `*` là Pareto chỉ vì baseline không nằm trong sweep; thực tế nó bị Sonnet-only dominate.
4. Trước khi đưa vào production cần kiểm thêm:
   - **Calibration** của confidence Haiku trên dữ liệu thật: tập eval giả lập giả định ticket khó thì confidence thấp, điều này chưa chắc đúng.
   - **Phân phối ticket thật** (tỉ lệ dễ/khó) và **drift** theo thời gian.
   - Kích thước mẫu và **khoảng tin cậy** của resolution: biên ở ngưỡng 0.6 chỉ 0.5pp, cần bootstrap hoặc tăng mẫu, và có thể chọn ngưỡng 0.7 cho an toàn.
   - Chất lượng "resolved" theo đánh giá người hoặc LLM-judge, không chỉ theo nhãn.
   - Latency p95 và TTFT khi escalate (hai lần call nối tiếp).
   - Chạy qua **cut gate** của bài 7, rồi shadow/canary trước khi bật cho toàn bộ traffic.

## Bài 4 · Prompt caching

1. Với Sonnet, hit rate hoà vốn là **20.8% với TTL 5 phút** (write ×1.25) và **51.3% với TTL 1 giờ** (write ×2.0). Nên trả thêm cho TTL 1 giờ khi traffic thưa: khoảng cách giữa hai request dùng chung prefix thường dài hơn 5 phút (agent nội bộ, giờ thấp điểm, batch rải rác), khiến cache 5 phút liên tục hết hạn và phải ghi lại. Mốc 51.3% chỉ là điểm hoà vốn của TTL 1 giờ **so với tắt cache**. Để chọn giữa hai TTL, phải so chi phí của mỗi TTL ở hit rate thực tế của chính nó. Gọi h₅ và h₁ là hit rate thực tế với TTL 5 phút và 1 giờ. Hệ số chi phí prefix (so với giá input thường) là `0.05·h₅ + 1.25·(1 − h₅)` cho TTL 5 phút và `0.05·h₁ + 2.0·(1 − h₁)` cho TTL 1 giờ. TTL 1 giờ chỉ rẻ hơn khi **h₁ > 0.385 + 0.615·h₅**. Các mốc cụ thể:
   - h₅ = 20.8% thì cần h₁ > 51.3% (trùng mốc hoà vốn với no-cache).
   - h₅ = 50% thì cần h₁ > 69.2%. Ví dụ h₅ = 50% và h₁ = 60%: TTL 5 phút có hệ số 0.650, TTL 1 giờ là 0.830, nên **5 phút vẫn rẻ hơn** dù h₁ đã vượt 51.3%. Với h₁ = 70%, hệ số giảm còn 0.635 và TTL 1 giờ mới rẻ hơn.
   - h₅ = 80% thì cần h₁ > 87.7%.

   Khi h₅ dưới 20.8%, TTL 5 phút còn đắt hơn tắt cache, nên mốc so sánh của TTL 1 giờ là 51.3% (so với no-cache). Kết luận: nâng lên TTL 1 giờ khi traffic thưa làm hit rate của TTL 5 phút thấp, **và** hit rate đo được với TTL 1 giờ phải tăng đủ nhiều để vượt ngưỡng trên. Nếu traffic dày (dưới 5 phút có một request) thì h₁ gần bằng h₅, và TTL 5 phút rẻ hơn.
2. Prefix cache khớp theo **chuỗi token từ đầu prompt**. Khi order ID (thay đổi theo từng request) đứng đầu, mỗi đơn hàng tạo ra một khoá cache riêng, nên 8.000 token system/policy/tools phía sau không bao giờ được dùng lại giữa các đơn: chỉ còn 2 hit / 8 miss (2 hit đến từ đơn A1 và B2 bị hỏi lại), so với 9 hit / 1 miss ở layout chuẩn. Mỗi lần miss vẫn **ghi cache** với hệ số ×1.25, nên trả premium mà gần như không bao giờ đọc lại. Với hit rate 0, request tốn $0.02540 so với $0.02140 khi không cache (**+18.7%**). Ứng viên `cut_prefix_order_id_first` ở bài 7 cũng tăng cost +11%.
3. Ở hit rate 80%, request tốn $0.01004, trong đó output (500 token × $10/MTok) là **$0.0050, chiếm khoảng 50%**. Khi chưa cache, output chỉ chiếm 23.4%. Phần prefix chỉ còn $0.00464 và suffix $0.0004, nên **đòn bẩy tiếp theo là output token**:
   - Giới hạn `max_tokens` và yêu cầu câu trả lời ngắn gọn hoặc có cấu trúc.
   - Giảm reasoning token không cần thiết.
   - Route ticket dễ sang model rẻ hơn (cascade ở bài 3), vì giá output của Haiku chỉ bằng 1/20 Sonnet.
   - Dùng Batch API (−50%) cho các tác vụ không cần realtime.
4. (tuỳ chọn) **Chưa đo**, vì chưa cài llama.cpp. Cách sẽ đo: chạy `llama-server` với `--cache-reuse`/slot cache, gửi cùng chuỗi 10 order ID theo hai layout, rồi ghi `tokens_cached`/`n_prompt_tokens_processed` và thời gian đến token đầu tiên của mỗi request. Kỳ vọng layout prefix ổn định trước có TTFT thấp hơn rõ từ request thứ 2 trở đi (chỉ cần xử lý khoảng 200 token mới), còn layout order ID lên đầu phải xử lý lại toàn bộ khoảng 8.200 token mỗi lần.

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0.85 có 8 hit, trong đó **7 là false hit**, tức **false-hit rate 88%**. Chỉ một paraphrase đúng được hit; bảy near-miss khác mã đơn, số điện thoại hoặc mã giảm giá đều vượt ngưỡng với similarity 0.89–0.93. Hậu quả với khách hàng: nhận **câu trả lời của người khác**, ví dụ trạng thái đơn #48213 cho người hỏi đơn #48291, xác nhận hoàn tiền sai đơn, hoặc báo mã SALE20 còn hiệu lực dựa trên kết quả của SALE50. Tệ hơn là **lộ dữ liệu cá nhân**: hỏi số điện thoại 0903123465 lại nhận danh sách đơn của 0903123456. Hệ thống trả lời rất tự tin, không có lỗi nào được ghi nhận, nên rất khó phát hiện.
2. Ở 0.95 false hit về 0, nhưng **hit cũng về 0**: cache vô dụng mà vẫn tốn cost embedding và lookup. Near-miss có similarity 0.83–0.93 (7/8 cặp nằm trong khoảng 0.89–0.93) **cao hơn** phần lớn paraphrase thật (0.51–0.92), nên không có ngưỡng nào tách được hai nhóm. Ở 0.90 vẫn còn 6/7 hit là sai. Similarity đo độ giống bề mặt, không đo việc "cùng đáp án"; một chữ số khác nhau gần như không đổi embedding nhưng đổi hoàn toàn đáp án. Cách đúng là thêm điều kiện khác trục: entity guard (0.85 + guard cho 1 hit, 0 false), hoặc không semantic-cache với câu hỏi phụ thuộc dữ liệu cá nhân.
3. Entity guard chỉ bắt được **token có chữ số**. Nó bỏ sót:
   - **Phủ định và cực tính**: "có được hoàn tiền không" và "không được hoàn tiền à", "nên" và "không nên".
   - **Thời gian viết bằng chữ**: "giao hôm nay" và "giao ngày mai", "thứ bảy" và "chủ nhật", "tháng sau".
   - **Entity không có số**: tên sản phẩm, màu, size chữ (M/L), thành phố ("phí ship Hà Nội" và "phí ship Đà Nẵng"), tên người, mã giảm giá toàn chữ ("FREESHIP" và "NEWUSER").
   - **Ngữ cảnh người dùng**: cùng câu "đơn của tôi đâu" từ hai khách khác nhau có cùng tập entity (rỗng) nhưng khác đáp án. Cache key phải chứa `user_id`/tenant.
   - Đơn vị và lượng viết bằng chữ ("hai cái" và "ba cái").

   Cần bổ sung: guard phủ định/từ khoá, NER cho địa danh và sản phẩm, scope cache theo user/tenant, và không cache các intent tra cứu dữ liệu cá nhân.
4. (tuỳ chọn) **Chưa đo**, vì không có `GEMINI_API_KEY` trong môi trường lab. Lập luận: embedding ngữ nghĩa thật kéo paraphrase lên cao (thường trên 0.9), nhưng cũng coi hai câu chỉ khác một mã số là **gần như trùng hệt**: mã đơn là token hiếm, ít trọng số ngữ nghĩa, nên near-miss có thể đạt 0.97–0.99. Bẫy trở nên **nặng hơn ở bản chất**. Mức hit cao hơn khiến đội dễ tin cache "hoạt động tốt" và nâng traffic, trong khi false hit nằm ngay ở vùng similarity cao nhất, nên tăng ngưỡng càng không cứu được. Entity guard vẫn hiệu quả vì nó không phụ thuộc embedding. Cách đo: `score_pairs(load_pairs(), embed_fn=get_embedding)`, rồi `sweep` các ngưỡng 0.80–0.99 có và không có guard.

## Bài 6 · Log sampling

1. Đo được: **50.000 → 8.538 log, giảm 5.9 lần**, giữ đủ 98/98 log ERROR. Cost log (1M log/ngày, 4 KB/log) giảm từ $2.10 xuống $0.36 mỗi ngày. Con số này thấp hơn mức "10–100×" vì tập giả lập có **11.3% trace phải giữ toàn bộ** (567 trace: 5% có WARN, 2% có ERROR, 3% chậm hơn 10s, 1% cost trên $1). Riêng nhóm này đã đóng góp 5.670 log, tức khoảng 66% số log giữ lại. Phần còn lại giữ 10% INFO và 1% DEBUG. Mức 10–100× chỉ đạt được khi tỉ lệ trace bất thường thấp (dưới 1%) và DEBUG chiếm phần lớn volume. Ngoài ra, mỗi trace chỉ có 10 log, ít hơn nhiều so với agent thật có nhiều bước.
2. Dùng chung `bucket(trace_id)` thì **mọi log cùng level trong một trace có cùng quyết định**. Vì ngưỡng lồng nhau (1% DEBUG nằm trong 10% INFO), một trace bình thường chỉ rơi vào một trong ba trường hợp:
   - Bucket dưới 1%: giữ đủ INFO và DEBUG.
   - Bucket từ 1% đến dưới 10%: giữ **toàn bộ INFO**, bỏ toàn bộ DEBUG. Ví dụ bucket 5% thì giữ hết INFO, bỏ hết DEBUG.
   - Bucket từ 10% trở lên: bỏ hết.

   Chỉ trace thuộc diện bắt buộc giữ (ERROR/WARN, chậm, đắt) mới luôn có đủ mọi level. Nhờ vậy, trace nào đã được giữ đều có **chuỗi INFO liền mạch** từ bước đầu đến bước cuối để đọc lại luồng agent. Nếu tung đồng xu riêng cho từng log, mỗi trace chỉ còn khoảng 10% số bước INFO rải rác, không trace nào liền mạch, nên không debug hay tái hiện được luồng. Thêm nữa, bucket là hàm băm deterministic, nên mọi service và collector cho cùng quyết định với một trace (consistent sampling) mà không cần trao đổi trạng thái, và chạy lại cũng ra cùng kết quả.
3. Head sampling quyết định giữ hay bỏ ngay từ đầu trace, khi **chưa biết latency và cost cuối cùng**. Vì vậy nó sẽ bỏ khoảng 90% các trace chậm hơn 10s và các trace tốn trên $1 (agent lặp vòng, gọi tool quá nhiều, context phình to). Đây đúng là các trace quan trọng nhất cho cả debug lẫn FinOps. Nó cũng bỏ các trace phát sinh WARN/ERROR ở bước sau. Tail sampling buffer cả trace đến khi kết thúc, rồi mới áp luật dựa trên kết quả.
4. Cách chỉnh policy:
   - Thêm một **luồng baseline nhỏ**: giữ trọn trace (cả DEBUG) cho khoảng 0.5–1% trace bình thường, chọn bằng một bucket riêng, để có mẫu đầy đủ của request bình thường.
   - Giữ **metrics và aggregate cho 100% trace** (latency, cost, số bước, tool calls) thay vì giữ log thô, vì metrics rẻ hơn log nhiều.
   - Dùng **dynamic/targeted sampling**: tạm tăng tỉ lệ cho một feature, tenant hoặc release mới trong vài ngày khi đang điều tra, rồi hạ lại.
   - Đặt log thô vào **tầng lưu trữ rẻ** (ví dụ S3 hoặc archive, không index) để rehydrate khi cần, chỉ index phần đã sampling.
   - Đặt ngân sách log theo GB hoặc event mỗi ngày, và tự giảm tỉ lệ INFO khi vượt ngân sách.

## Bài 7 · Cut-validation gate

1. Rẻ nhất là **100% Haiku 5.5: $0.00049/resolved (−94%)**. So sánh: cascade 0.6 tốn $0.00199 (−76%), scale-to-zero $0.0068 (−17%), order-ID-first $0.0091 (+11%). Haiku bị loại vì **chất lượng**: eval chỉ 0.818, dưới mức tối thiểu 0.90 (`eval_below_min`), và giảm 0.102 so với baseline 0.92, vượt mức cho phép 0.02 (`eval_regression`). Khoảng 18% ticket bị giải quyết sai, kéo theo escalation sang người và mất khách, và các chi phí này không nằm trong con số cost per resolved của LLM (xem bài 1). Ứng viên duy nhất **PASS** là cascade 0.6: eval 0.905, p95 latency 3.900 ms, p95 TTFT 700 ms, cost −76%.
2. Scale-to-zero FAIL vì cold start làm p95 latency lên 9.400 ms (SLO 4.000) và p95 TTFT lên 8.900 ms (SLO 800). Các cách giữ phần lớn khoản tiết kiệm (−17%) mà vẫn qua SLO:
   - **Scale-to-one** (min replicas = 1) ban đêm thay vì scale-to-zero, hoặc giữ một **warm pool** nhỏ hoặc instance GPU nhỏ hơn.
   - **Fallback sang API** (Sonnet hoặc Haiku qua provider) khi chưa có replica ấm. Request chạy qua API trong lúc self-hosted khởi động, nên người dùng không phải chờ cold start.
   - **Pre-warm theo lịch** trước giờ có traffic, và giảm thời gian cold start (image và model đã cache sẵn trên node, snapshot).

   Cách đầu tiên có thể chạy lại gate ngay để xác nhận TTFT dưới 800 ms.
3. Mục đích của một lần cắt cost là giảm cost. Nếu cost không giảm, thì thay đổi này chỉ mang thêm **rủi ro mà không có lợi ích**: thêm độ phức tạp, thêm cấu hình và thêm khả năng hỏng. Ứng viên order-ID-first thậm chí **tăng 11%** (trả write premium mà không có hit), nhưng eval và latency vẫn bình thường, nên nếu chỉ kiểm chất lượng thì nó sẽ lọt qua. Dùng `>=` (cost bằng nhau cũng FAIL) buộc mỗi thay đổi phải chứng minh được khoản tiết kiệm đo được. Điều này còn bắt được các lỗi cấu hình ngầm như prefix sai thứ tự, cache không hit hay TTL sai, mà không ai nhận ra nếu chỉ nhìn dashboard chất lượng.
4. Gắn script ở các chỗ sau:
   - **Bước bắt buộc trong CI/CD** cho mọi PR đổi cấu hình router, model, prompt, cache hay hạ tầng serving. Pipeline chạy eval suite, sinh `candidate.json`, rồi chạy `gate.py baseline.json candidate.json`. Exit code 1 thì chặn merge hoặc deploy.
   - **Chạy lại trong canary/shadow** với traffic thật trước khi rollout 100%.
   - **Chạy định kỳ** sau khi deploy để bắt drift.
   - Baseline cập nhật sau mỗi lần ship thành công.

   **Quyền override**: chỉ người sở hữu SLO và chất lượng (product/service owner) **cùng** một người bên FinOps hoặc platform cùng duyệt (two-person rule). Override phải có lý do bằng văn bản, thời hạn và ticket theo dõi, và được ghi log để audit. Tác giả của thay đổi không được tự override.
