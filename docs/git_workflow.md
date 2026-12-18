# Quy trình Git cho nhóm 4 người

## 1. Việc M1 làm một lần khi tạo repo GitHub

```bash
# Tại thư mục gốc repo local (đã có sẵn commit + các nhánh)
git remote add origin <URL-repo-GitHub>
git push -u origin main
git push -u origin develop
git push -u origin feat/a-problem feat/b-preprocess feat/e-classification feat/d-rules
```

Trên GitHub:
1. Thêm 3 bạn còn lại làm **Collaborator** (Settings → Collaborators).
2. Settings → Branches: bảo vệ `main` và `develop`:
   - Require a pull request before merging;
   - Require approvals: 1;
   - Không cho force push / xóa nhánh.
3. Sửa `.github/CODEOWNERS` thay các `@...-handle` bằng username GitHub thật rồi commit vào `develop`.
4. Tạo Issues theo tuần + Milestones (Mốc 1–4), assign người, ghi branch + sản phẩm + deadline.
5. Cập nhật `docs/team.md` với tên/MSSV/GitHub thật của cả nhóm.

## 2. Mỗi thành viên bắt đầu

```bash
git clone <URL-repo-GitHub>
cd bank-marketing
git config user.name "Tên của bạn"
git config user.email "email-GitHub-của-bạn"

git switch feat/<branch-cua-minh>
# code trên đúng file mình sở hữu...
```

- **Không** commit trực tiếp lên `main`/`develop`.
- **Không** checkout/sửa file của người khác.
- Raw data không nằm trong git: chạy `python scripts/download_data.py` (hoặc copy từ drive chung) rồi `python scripts/verify_setup.py`.

## 3. Vòng làm việc

```bash
# trước khi bắt đầu làm / trước khi PR: đồng bộ với develop mới nhất
git fetch origin
git rebase origin/develop

# commit nhỏ, rõ việc
git add <file-cua-minh>
git commit -m "feat(B): them so sanh 2 chien luoc unknown"
git push -u origin feat/<branch-cua-minh>
```

- Tạo **Pull Request → `develop`** (không phải `main`), chọn reviewer theo bảng vòng tròn trong `docs/team.md`.
- PR phải ghi: Issue liên quan, file thay đổi, cách đã kiểm tra (`python scripts/verify_setup.py`, `pytest -q`...).
- Reviewer approve → merge bằng **Create a merge commit** (không squash) → xóa branch trên GitHub.
- Sau khi merge: `git switch develop && git pull`, tạo branch mới cho task kế tiếp từ `develop`.

## 4. Chia nhánh theo task, không ôm 1 branch 4 tuần

- Branch ban đầu đã tạo sẵn cho task đầu tiên của mỗi người.
- Task tiếp theo tạo branch mới từ `develop` mới nhất: `feat/c-eda`, `feat/ext1-two-versions`, `feat/f-clustering`, `feat/g-error-analysis`, `feat/g-evaluation`, `docs/h-...`.
- Nếu branch cũ đã lỡ làm nhiều thứ: tách PR nhỏ nếu được, hoặc ít nhất đừng để quá 2–3 ngày không PR.

## 5. Xử lý xung đột & bất biến

- **Notebook**: mỗi notebook một chủ. Trước khi commit xóa output (Clear All Outputs) để tránh conflict; cuối tuần 4 M1 chạy lại toàn bộ và commit bản có output. Không commit output rác.
- **File dùng chung**: `config.py`, `preprocess.py`, `viz.py`, `pred_final.csv`, `bank_clean_v1.parquet` — không sửa nếu không phải chủ. Muốn đổi: Issue + tag cả nhóm + M1 đồng ý; ưu tiên chỉ thêm, không đổi chữ ký cũ.
- **Rebase conflict**: báo chủ file, không tự ý chọn bừa “accept incoming/current”; nhờ chủ file quyết định.
- **Recycle**: không `git push --force` lên nhánh chung.

## 6. Commit message gợi ý

```text
feat(B): them get_preprocessor strategy keep_unknown/mode_train
fix(E): sua ro ri duration trong pipeline
docs(report): viet muc 05b phan tich loi
chore(repo): cap nhat requirements
```

## 7. Nếu một người chậm tiến độ

- Ngày 1: nhắc trực tiếp + kiểm tra commit/PR.
- Quá 2 ngày không có commit/PR hoặc không phản hồi: mở Issue, ghi vào `docs/log/M1.md` (nhật ký tuần), xin **bản partial/stub** để người khác chạy tiếp bằng mock; tái phân công phần còn lại, cập nhật `docs/team.md` và Phụ lục C.
- Không tự sửa file của người chậm khi chưa có thỏa thuận; nếu tiếp quản thì ghi rõ trên Issue ai làm phần nào để giữ minh chứng đóng góp.
