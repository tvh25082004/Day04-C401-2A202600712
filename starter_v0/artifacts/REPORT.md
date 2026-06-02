# Day 04 Lab v2 Report — Research Agent

> **File này gồm 2 phần:**
> - **PHẦN A — Giới thiệu agent**: cho team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ v0–v3, failure analysis, eval cases, live chat, reflection.

## Team

- **Student ID**: 2A202600712
- **Provider/model**: OpenRouter (local proxy 9Router) / gpt-4o-mini
- **Team**: Individual

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research Agent: tìm tweet theo tài khoản/ chủ đề, tra tin tức web, đọc URL, tra cứu Wikipedia, tìm paper arXiv, tìm video YouTube, kiểm tra company policy nội bộ, và tổng hợp thành digest markdown. Hỗ trợ gửi lên Telegram khi được xác nhận.

**Link dùng thử (deploy):**
> URL: http://localhost:8501 (chạy local bằng `streamlit run app.py`)

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại người dùng khi thiếu thông tin | không |
| timeline | Lấy tweet mới nhất của một tài khoản X | không |
| social_search | Tìm tweet theo từ khóa (Latest/Top) | không |
| lookup | Tra cứu web/tin tức (có topic & timeframe) | không |
| fetch | Đọc nội dung một URL | không |
| format | Trình bày dữ liệu thành markdown digest | không |
| send | Gửi văn bản lên Telegram (cần xác nhận trước) | không |
| policy | Tìm trong company policy nội bộ | không |
| papers | Tìm paper trên arXiv | không |
| paper_text | Tải PDF arXiv và trích text | không |
| wikipedia | Tra Wikipedia cho kiến thức nền tảng | **có** (bonus) |
| youtube_search | Tìm video YouTube qua Invidious | **có** (bonus) |

## A3. Câu hỏi mẫu để thử

1. "Tweet mới nhất của Sam Altman là gì?" → timeline
2. "Tin tức AI hôm nay có gì nổi bật?" → lookup news
3. "Black hole là gì? Giải thích ngắn gọn." → wikipedia
4. "Tìm video YouTube về transformer architecture" → youtube_search
5. "Tóm tắt 5 tweet mới nhất giúp mình" (thiếu handle) → clarify

---

# PHẦN B — Chi tiết / Bằng chứng

## B1. Version Evidence

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline (starter prompt khuyến khích guess+act) | — | 0.75 | 0.75 | runs/v0_B_base_openrouter_20260602T151707091845.json |
| v1 | system_prompt.md — rewrite với routing rules | Explicit rules sẽ fix 5 failures (R08,R10,R11,R12,R14) | 0.75 | 0.95 | runs/v1_B_base_openrouter_20260602T151944780937.json |
| v2 | system_prompt.md — parallel-call refinement | M06 fail vì model gọi cả lookup+social_search sau khi user bảo "bỏ Twitter" | 0.95 | 1.0 | runs/v2_B_base_openrouter_20260602T152101110275.json |
| v3 | system_prompt.md + tools.yaml + 2 tools mới | Thêm wikipedia, youtube_search; fix policy_area routing | 1.0 | 1.0 | runs/v3_B_base_openrouter_20260602T191733590286.json |

**Accuracy progression:** 0.75 → 0.95 → 1.0 → 1.0 (base eval, 20 cases)

## B2. Failure Analysis

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R08 (v0) | out_of_scope | timeline | Model gọi tool khi user hỏi toán | Thêm rule "out-of-scope → no_tool" trong v1 |
| R10 (v0) | missing_info | timeline guess | Model đoán handle thay vì clarify | Thêm rule "thiếu handle → clarify" trong v1 |
| R11 (v0) | missing_info | timeline/fetch guess | Model đoán URL thay vì clarify | Thêm rule "thiếu URL → clarify" trong v1 |
| R12 (v0) | wrong_boundary | send | Model gửi tool ngay không confirm | Thêm rule "confirm-before-send → clarify yes_no" trong v1 |
| R14 (v0) | out_of_scope | timeline | Model gọi tool cho câu coding | Thêm rule "out-of-scope → no_tool" trong v1 |
| M06 (v1) | wrong_tool | lookup + social_search | Model vẫn gọi social_search sau khi user bảo bỏ Twitter | Thêm rule "latest turn override, parallel chỉ khi được yêu cầu" trong v2 |

## B3. Team Eval Cases

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01 | Encyclopedic concept → wikipedia | wikipedia | PASS |
| G02 | Video request → youtube_search | youtube_search | PASS |
| G03 | Policy query → policy(source_citation) | policy | PASS |
| G04 | Specific URL → fetch | fetch | PASS |
| G05 | English social query → social_search | social_search | PASS |
| G06 | Multi-turn: timeline then switch to policy | policy | PASS |
| G07 | Multi-turn: wikipedia then switch to youtube | youtube_search | PASS |
| G08 | Multi-turn: lookup then format bullets | format | PASS |
| G09 | Multi-turn: timeline then correction to social_search | social_search | PASS |
| G10 | Single-turn: confirmed send | send(confirmed=true) | PASS |

10/10 PASS. Run file: runs/v3_B_group_openrouter_20260602T191701493093.json

## B4. Live Chat Evidence

| Turn | User Request | Tool Calls | Version | Outcome |
|---|---|---|---|---|
| 1 | "Tweet mới nhất của Sam Altman là gì?" | timeline(screenname=sama) | v3 | ✅ tool routed correctly, handle mapped |
| 2 | "Đọc giúp mình bài này: https://openai.com/research/" | fetch(url=...) | v3 | ✅ URL routed to fetch |
| 3 | "Gửi bài này lên Telegram: Test message. Tôi xác nhận." | send(confirmed=true) | v3 | ✅ confirmed send with correct args |

Full transcripts saved in `transcripts/*.transcript.json`.

## B5. Bonus Evidence

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| wikipedia (new tool) | tools/wikipedia/TOOL.md, tools/wikipedia/tool.py | Tìm kiếm Wikipedia tiếng Việt/Anh tự động | Wikipedia API rate limit; fallback tiếng Anh nếu query không có ký tự Việt |
| youtube_search (new tool) | tools/youtube_search/TOOL.md, tools/youtube_search/tool.py | Tìm video YouTube qua Invidious, không cần API key | Invidious instances có thể bị chặn; code fallback qua nhiều mirror |
| send (Telegram) | tools/send/TOOL.md, tools/send/tool.py | Gửi Telegram khi user confirm | Guard: confirmed=false trả về needs_confirmation; prompt yêu cầu clarify trước |
| UI (Streamlit) | app.py | Chat UI với tool results expander | Streamlit chạy local; có thể expose qua Cloudflare Tunnel |

## B6. Reflection

- **Which fixes belonged in `system_prompt.md`?**
  - Hầu hết các routing rules: name→handle map, topic/timeframe defaults, parallel call rules, confirm-before-write, out-of-scope refusal.
  - Prompt engineering là nơi hiệu quả nhất để sửa lỗi routing vì model đọc system prompt đầu tiên.

- **Which fixes belonged in `tools.yaml`?**
  - Mô tả tool và parameter declarations. Cần cập nhật khi thêm tool mới (wikipedia, youtube_search) hoặc sửa description cho rõ ràng hơn.
  - `policy_area` enum values cần được khai báo đầy đủ để model chọn đúng.

- **Which failure needed manual review instead of automatic grading?**
  - G10 (send với confirmed=true) — cần human review để biết user có thực sự muốn gửi không. Eval chỉ kiểm tra routing + args, không kiểm tra nội dung thực tế.
  - Các multi-turn case (M06, G07) đôi khi cần manual review vì eval gộp tất cả turn vào một message.

- **What would you improve next?**
  1. Thêm multi-turn eval thực sự (nhiều vòng tool call, không gộp turn).
  2. Thêm tool `calculator` / `code_executor` cho các câu hỏi ngoài phạm vi research.
  3. Cải thiện Invidious fallback cho youtube_search (thêm mirror từ cộng đồng).
  4. Deploy lên Streamlit Cloud hoặc Vercel để team khác dùng thử online.
