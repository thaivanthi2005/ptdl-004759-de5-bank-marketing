# Quy trình Git cho nhóm 4 người

## 1. Việc A làm một lần khi tạo repo GitHub

```bash
# Tại thư mục gốc repo local (đã có sẵn commit + các nhánh)
git remote add origin <URL-repo-GitHub>
git push -u origin main
git push -u origin develop
git push -u origin feat/a-problem feat/b-preprocess feat/c-classification feat/d-rules
```

Trên GitHub:
1. Thêm 3 bạn còn lại làm **Collaborator** (Settings → Collaborators).
2. Settings → Branches: bảo vệ `main` và `develop`:
   - Require a pull request before merging;
   - Require approvals: 1;
   - Không cho force push / xóa nhánh.
3. Sửa `.github/CODEOWNERS` thay các `@...-handle` bằng username GitHub thật rồi commit vào `develop`.
4. Tạo Issues theo đầu việc, assign người, ghi branch + sản phẩm cần bàn giao.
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

- Mỗi người chỉ dùng **đúng 1 nhánh có sẵn** của mình: `feat/a-problem` (A), `feat/b-preprocess` (B), `feat/c-classification` (C), `feat/d-rules` (D).
- **Không** tạo thêm nhánh, **không** xóa nhánh, **không** commit trực tiếp lên `main`/`develop`.
- **Không** checkout/sửa file của người khác.
- Raw data không nằm trong git: chạy `python scripts/download_data.py` (hoặc copy từ drive chung) rồi `python scripts/verify_setup.py`.
- **Ai cũng làm tính toán:** mỗi người (A, B, C, D) trực tiếp code + chạy notebook + tạo bảng/hình kết quả cho phần mình; không đẩy việc tính toán sang người khác.
- Cả nhóm bắt đầu ngay bằng mock trong `data/sample/` + hợp đồng `docs/contracts.md`; không chờ người khác xong mới làm.

## 3. Vòng làm việc

```bash
# trước khi bắt đầu làm / trước khi PR: đồng bộ develop mới nhất vào nhánh của mình
git fetch origin
git merge origin/develop

# commit nhỏ, rõ việc
git add <file-cua-minh>
git commit -m "feat(B): them so sanh 2 chien luoc unknown"
git push -u origin feat/<branch-cua-minh>
```

- Tạo **Pull Request → `develop`** (không phải `main`), chọn reviewer theo bảng vòng tròn trong `docs/team.md`.
- PR phải ghi: Issue liên quan, file thay đổi, cách đã kiểm tra (`python scripts/verify_setup.py`, `pytest -q`...).
- Reviewer approve → merge bằng **Create a merge commit** (không squash) → **không xóa nhánh**.
- Sau khi merge: vẫn ở nhánh của mình, chạy `git fetch origin && git merge origin/develop && git push origin feat/<branch-cua-minh>` rồi làm tiếp đầu việc kế tiếp trên chính nhánh đó.
- Không merge `feat/...` của bạn khác vào nhánh mình; chỉ merge `origin/develop`.

## 4. Bốn nhánh cố định — không tạo thêm, không chờ nhau

- Chỉ có đúng 4 nhánh `feat/...` ở trên; mỗi người 1 nhánh, sống suốt dự án. Không tạo nhánh mới, không xóa nhánh.
- Đầu việc mới = Issue mới + commit mới trên nhánh của mình. Xong đầu việc nhỏ nào mở **PR nhỏ ngay đầu việc đó** (không gom cả khối vào 1 PR to).
- Làm song song: dùng mock `data/sample/` + hợp đồng `docs/contracts.md` để code ngay; ai xong phần nhỏ nào merge `develop` sớm phần đó, người khác `git fetch origin && git merge origin/develop` để lấy tiếp — không chờ cả khối.

## 5. Xử lý xung đột & bất biến

- **Notebook**: mỗi notebook một chủ. Trước khi commit xóa output (Clear All Outputs) để tránh conflict; khi chốt báo cáo A chạy lại toàn bộ và commit bản có output. Không commit output rác.
- **File dùng chung**: `config.py`, `preprocess.py`, `viz.py`, `pred_final.csv`, `bank_clean_v1.parquet` — không sửa nếu không phải chủ. Muốn đổi: Issue + tag cả nhóm + A đồng ý; ưu tiên chỉ thêm, không đổi chữ ký cũ.
- **Merge conflict (khi merge `origin/develop`)**: chạy `git status` xem file conflict; báo chủ file, không tự ý chọn bừa “accept incoming/current”; sửa tay → `git add <file>` → `git commit` để hoàn tất merge; muốn hủy thì `git merge --abort`.
- **Không `git push --force`** lên bất kỳ nhánh nào.

## 6. Commit message gợi ý

```text
feat(B): them get_preprocessor strategy keep_unknown/mode_train
fix(E): sua ro ri duration trong pipeline
docs(report): viet muc 05b phan tich loi
chore(repo): cap nhat requirements
```

## 7. Nếu một người bị chậm hoặc vắng

- Nhắc trực tiếp và kiểm tra commit/PR trên branch của người đó.
- Nếu chưa có tiến triển hoặc không phản hồi: mở Issue, ghi vào `docs/log/A.md`, xin **bản partial/stub** để người khác chạy tiếp bằng mock; tái phân công phần còn lại, cập nhật `docs/team.md` và Phụ lục C.
- Không tự sửa file của người khác khi chưa có thỏa thuận; nếu tiếp quản thì ghi rõ trên Issue ai làm phần nào để giữ minh chứng đóng góp.
