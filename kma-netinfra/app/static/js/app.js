/* KMA-NetInfra — Single-Page Application (Vanilla JS, không phụ thuộc CDN) */
(function () {
  "use strict";

  const STATE = {
    user: null,
    route: "dashboard",
    timer: null,
  };

  const ROLE_LABELS = {
    ADMIN: "Quản trị viên",
    ENGINEER: "Kỹ sư mạng",
    OPERATOR: "Vận hành NOC",
    LEADER: "Lãnh đạo TT CNTT",
    USER: "Cán bộ / Giảng viên",
  };

  const NAV_ITEMS = [
    { id: "dashboard", label: "Tổng quan NOC", icon: "📊", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER", "USER"] },
    { id: "topology", label: "Sơ đồ Topology", icon: "🗺️", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "devices", label: "Thiết bị mạng", icon: "🖥️", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "ipam", label: "IPAM & VLAN", icon: "🌐", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "monitoring", label: "Giám sát & Cảnh báo", icon: "📡", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "incidents", label: "Quản lý Sự cố", icon: "🎫", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER", "USER"] },
    { id: "maintenance", label: "Lịch Bảo trì", icon: "🛠️", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "backups", label: "Sao lưu Cấu hình", icon: "💾", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "reports", label: "Báo cáo & SLA", icon: "📑", roles: ["ADMIN", "ENGINEER", "OPERATOR", "LEADER"] },
    { id: "users", label: "Người dùng & RBAC", icon: "👥", roles: ["ADMIN"] },
    { id: "audit", label: "Nhật ký Kiểm toán", icon: "📜", roles: ["ADMIN", "LEADER"] },
  ];

  // --- Helpers ---
  const $ = (sel) => document.querySelector(sel);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const can = (...roles) => STATE.user && (STATE.user.role === "ADMIN" || roles.includes(STATE.user.role));

  function toast(msg, type = "info") {
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    $("#toast-container").appendChild(el);
    setTimeout(() => el.remove(), 3500);
  }

  async function api(path, opts = {}) {
    const res = await fetch(path, {
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
      body: opts.body && typeof opts.body !== "string" ? JSON.stringify(opts.body) : opts.body,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (res.status === 401 && path !== "/api/auth/login") {
        STATE.user = null;
        showLogin();
      }
      throw new Error(data.error || `Lỗi HTTP ${res.status}`);
    }
    return data;
  }

  function openModal(title, html) {
    $("#modal-title").textContent = title;
    $("#modal-body").innerHTML = html;
    $("#modal-backdrop").classList.remove("hidden");
  }
  function closeModal() {
    $("#modal-backdrop").classList.add("hidden");
  }

  function statusBadge(st) {
    const map = {
      active: ["Hoạt động", "green"],
      up: ["Hoạt động", "green"],
      down: ["Mất kết nối", "red"],
      degraded: ["Suy hao", "amber"],
      maintenance: ["Đang bảo trì", "amber"],
      retired: ["Ngừng dùng", "gray"],
      open: ["Đang mở", "red"],
      acknowledged: ["Đã xác nhận", "amber"],
      resolved: ["Đã xử lý", "green"],
      assigned: ["Đã phân công", "blue"],
      in_progress: ["Đang xử lý", "amber"],
      closed: ["Đã đóng", "gray"],
      planned: ["Đã lên lịch", "blue"],
      completed: ["Hoàn tất", "green"],
      cancelled: ["Đã hủy", "gray"],
      allocated: ["Đã cấp phát", "blue"],
      reserved: ["Dự phòng", "amber"],
      free: ["Còn trống", "green"],
      CRITICAL: ["Nghiêm trọng", "red"],
      HIGH: ["Cao", "amber"],
      URGENT: ["Khẩn cấp", "red"],
      WARNING: ["Cảnh báo", "amber"],
      MEDIUM: ["Trung bình", "blue"],
      INFO: ["Thông tin", "blue"],
      LOW: ["Thấp", "gray"],
    };
    const [lbl, cls] = map[st] || [st || "—", "gray"];
    return `<span class="badge badge-${cls}">${esc(lbl)}</span>`;
  }

  function progressBar(pct, warnAt = 75, critAt = 90) {
    const v = Math.max(0, Math.min(100, Number(pct) || 0));
    const cls = v >= critAt ? "red" : v >= warnAt ? "amber" : "green";
    return `<div style="display:flex;align-items:center;gap:8px;"><div class="progress" style="flex:1;"><div class="progress-bar ${cls}" style="width:${v}%"></div></div><span class="mono">${v}%</span></div>`;
  }

  // --- Auth & Shell ---
  function showLogin() {
    clearInterval(STATE.timer);
    $("#app-shell").classList.add("hidden");
    $("#login-screen").classList.remove("hidden");
    if (location.hash !== "#/login") location.hash = "#/login";
  }

  function showApp() {
    $("#login-screen").classList.add("hidden");
    $("#app-shell").classList.remove("hidden");
    $("#user-fullname").textContent = STATE.user.full_name;
    $("#user-role-badge").textContent = ROLE_LABELS[STATE.user.role] || STATE.user.role;
    $("#user-avatar").textContent = (STATE.user.username || "U").slice(0, 2).toUpperCase();
    renderNav();
    const hashRoute = (location.hash || "#/dashboard").replace(/^#\/?/, "").split("?")[0] || "dashboard";
    navigate(hashRoute === "login" ? "dashboard" : hashRoute);
  }

  function renderNav() {
    const allowed = NAV_ITEMS.filter((i) => i.roles.includes(STATE.user.role));
    $("#sidebar-nav").innerHTML = allowed
      .map(
        (i) =>
          `<a href="#/${i.id}" class="nav-item ${STATE.route === i.id ? "active" : ""}" data-route="${i.id}"><span class="nav-icon">${i.icon}</span><span>${esc(i.label)}</span></a>`
      )
      .join("");
  }

  async function navigate(route) {
    clearInterval(STATE.timer);
    if (!STATE.user) return showLogin();
    const item = NAV_ITEMS.find((i) => i.id === route && i.roles.includes(STATE.user.role)) || NAV_ITEMS[0];
    STATE.route = item.id;
    if (location.hash !== `#/${item.id}`) location.hash = `#/${item.id}`;
    renderNav();
    $("#page-title").textContent = item.label;
    $("#view-container").innerHTML = `<div class="card"><div class="card-body text-muted">Đang tải dữ liệu...</div></div>`;
    try {
      await VIEWS[item.id]();
    } catch (e) {
      $("#view-container").innerHTML = `<div class="alert-box error">${esc(e.message)}</div>`;
    }
  }

  // --- VIEWS ---
  const VIEWS = {
    async dashboard() {
      const d = await api("/api/dashboard");
      if (STATE.user.role === "USER") {
        const my = d.my_incidents || [];
        $("#view-container").innerHTML = `
          <div class="kpi-grid">
            <div class="kpi-card green"><div class="kpi-label">Thiết bị hoạt động</div><div class="kpi-value">${d.devices.active}/${d.devices.total}</div><div class="kpi-sub">Độ sẵn sàng 30 ngày: ${d.monitoring.uptime_pct}%</div></div>
            <div class="kpi-card blue"><div class="kpi-label">Độ trễ trung bình</div><div class="kpi-value">${d.monitoring.avg_latency_ms} ms</div><div class="kpi-sub">Hạ tầng mạng KMA</div></div>
            <div class="kpi-card amber"><div class="kpi-label">Phiếu sự cố của tôi</div><div class="kpi-value">${my.length}</div><div class="kpi-sub">Theo dõi trạng thái xử lý</div></div>
          </div>
          <div class="card">
            <div class="card-header"><h3>Phiếu sự cố bạn đã gửi</h3><button class="btn btn-primary btn-sm" id="btn-user-new-inc">+ Báo cáo sự cố mạng</button></div>
            <div class="table-wrap"><table><thead><tr><th>Mã phiếu</th><th>Tiêu đề</th><th>Ưu tiên</th><th>Trạng thái</th><th>Ngày tạo</th></tr></thead><tbody>
              ${my.map((t) => `<tr><td class="mono">${esc(t.ticket_code)}</td><td>${esc(t.title)}</td><td>${statusBadge(t.priority)}</td><td>${statusBadge(t.status)}</td><td class="mono">${esc(t.created_at)}</td></tr>`).join("") || '<tr><td colspan="5" class="text-muted">Chưa có phiếu sự cố nào.</td></tr>'}
            </tbody></table></div>
          </div>`;
        $("#btn-user-new-inc").onclick = () => navigate("incidents");
        return;
      }

      const typeRows = Object.entries(d.devices.by_type || {})
        .sort((a, b) => b[1] - a[1])
        .map(([k, v]) => {
          const pct = d.devices.total ? Math.round((v / d.devices.total) * 100) : 0;
          return `<div style="margin-bottom:8px;"><div style="display:flex;justify-content:space-between;font-size:12.5px;"><span>${esc(k)}</span><b>${v}</b></div><div class="progress"><div class="progress-bar" style="width:${pct}%"></div></div></div>`;
        })
        .join("");

      const topCpu = (d.monitoring.top_cpu || [])
        .map(
          (m) =>
            `<tr><td><b>${esc(m.hostname)}</b></td><td>${progressBar(m.cpu_pct, 75, 90)}</td><td>${progressBar(m.memory_pct, 80, 92)}</td><td class="mono">${m.latency_ms} ms</td></tr>`
        )
        .join("");

      const recentAlerts = (d.alerts.recent || [])
        .map(
          (a) =>
            `<tr><td>${statusBadge(a.severity)}</td><td><b>${esc(a.device_hostname)}</b></td><td>${esc(a.title)}</td><td>${statusBadge(a.status)}</td><td class="mono">${esc(a.created_at)}</td></tr>`
        )
        .join("");

      $("#view-container").innerHTML = `
        <div class="kpi-grid">
          <div class="kpi-card green"><div class="kpi-label">Thiết bị hoạt động</div><div class="kpi-value">${d.devices.active} / ${d.devices.total}</div><div class="kpi-sub">Down: ${d.devices.down} · Bảo trì: ${d.devices.maintenance}</div></div>
          <div class="kpi-card red"><div class="kpi-label">Cảnh báo đang mở</div><div class="kpi-value">${d.alerts.open_total}</div><div class="kpi-sub">Nghiêm trọng: ${d.alerts.by_severity.CRITICAL || 0} · Cảnh báo: ${d.alerts.by_severity.WARNING || 0}</div></div>
          <div class="kpi-card amber"><div class="kpi-label">Phiếu sự cố mở</div><div class="kpi-value">${d.incidents.open_total}</div><div class="kpi-sub">Đang xử lý: ${d.incidents.by_status.in_progress || 0}</div></div>
          <div class="kpi-card blue"><div class="kpi-label">Tỷ lệ sử dụng IP</div><div class="kpi-value">${d.ipam.utilization_pct}%</div><div class="kpi-sub">Đã cấp: ${d.ipam.allocated} · Dự phòng: ${d.ipam.reserved}</div></div>
          <div class="kpi-card"><div class="kpi-label">Sẵn sàng SLA (30 ngày)</div><div class="kpi-value">${d.monitoring.uptime_pct}%</div><div class="kpi-sub">Độ trễ TB: ${d.monitoring.avg_latency_ms} ms</div></div>
        </div>
        <div class="grid-2">
          <div class="card"><div class="card-header"><h3>Top 5 thiết bị tải CPU cao nhất</h3></div><div class="table-wrap"><table><thead><tr><th>Thiết bị</th><th>CPU</th><th>RAM</th><th>Độ trễ</th></tr></thead><tbody>${topCpu}</tbody></table></div></div>
          <div class="card"><div class="card-header"><h3>Phân bố thiết bị theo chủng loại</h3></div><div class="card-body">${typeRows}</div></div>
        </div>
        <div class="card">
          <div class="card-header"><h3>Cảnh báo hạ tầng gần đây</h3><a href="#/monitoring" class="btn btn-light btn-sm">Xem tất cả</a></div>
          <div class="table-wrap"><table><thead><tr><th>Mức độ</th><th>Thiết bị</th><th>Nội dung cảnh báo</th><th>Trạng thái</th><th>Thời điểm</th></tr></thead><tbody>${recentAlerts}</tbody></table></div>
        </div>`;
    },

    async topology() {
      const data = await api("/api/topology");
      const tiers = [
        { label: "Tầng Biên (Router)", types: ["ROUTER"], y: 60 },
        { label: "Tường lửa (Firewall)", types: ["FIREWALL", "LOAD_BALANCER"], y: 175 },
        { label: "Tầng Lõi (Core & WLC)", types: ["CORE_SWITCH", "WIRELESS_CONTROLLER"], y: 290 },
        { label: "Tầng Phân phối & Máy chủ", types: ["DISTRIBUTION_SWITCH", "SERVER"], y: 410 },
        { label: "Tầng Truy cập & Wi-Fi AP", types: ["ACCESS_SWITCH", "ACCESS_POINT"], y: 530 },
      ];
      const W = 1160, H = 620;
      const pos = {};
      tiers.forEach((t) => {
        const nodes = data.nodes.filter((n) => t.types.includes(n.device_type));
        const gap = W / (nodes.length + 1);
        nodes.forEach((n, idx) => {
          pos[n.id] = { x: Math.round(gap * (idx + 1)), y: t.y, node: n };
        });
      });

      const statusColor = (st) => (st === "active" || st === "up" ? "#15803d" : st === "down" ? "#dc2626" : "#d97706");
      const linkSvg = data.links
        .map((l) => {
          const a = pos[l.source_device_id], b = pos[l.target_device_id];
          if (!a || !b) return "";
          const dash = l.link_type === "LOGICAL" ? 'stroke-dasharray="5,4"' : "";
          const stroke = statusColor(l.status);
          return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${stroke}" stroke-width="${l.bandwidth_mbps >= 10000 ? 2.5 : 1.5}" ${dash} opacity="0.8"/>`;
        })
        .join("");

      const tierLabels = tiers
        .map((t) => `<text x="12" y="${t.y + 4}" font-size="11" fill="#64748b" font-weight="600">${esc(t.label)}</text>`)
        .join("");

      const nodeSvg = Object.values(pos)
        .map(({ x, y, node }) => {
          const col = statusColor(node.status);
          return `<g class="topo-node" data-id="${node.id}" transform="translate(${x - 68}, ${y - 24})">
            <rect width="136" height="48" rx="8" fill="#ffffff" stroke="${col}" stroke-width="2"/>
            <circle cx="12" cy="14" r="4.5" fill="${col}"/>
            <text x="22" y="18" font-size="11" font-weight="700" fill="#0f1e36">${esc(node.hostname)}</text>
            <text x="12" y="34" font-size="10" fill="#64748b">${esc(node.management_ip)} · ${esc(node.device_type.split("_")[0])}</text>
          </g>`;
        })
        .join("");

      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Sơ đồ Topology phân tầng mạng Học viện Kỹ thuật Mật mã</h3>
            <div class="toolbar">
              <span class="badge badge-green">● Hoạt động</span>
              <span class="badge badge-amber">● Bảo trì / Suy hao</span>
              <span class="badge badge-red">● Mất kết nối</span>
            </div>
          </div>
          <div class="card-body">
            <div class="topo-box">
              <svg viewBox="0 0 ${W} ${H}" width="100%" height="580">${tierLabels}${linkSvg}${nodeSvg}</svg>
            </div>
            <p class="text-muted mt-12">Nhấn vào bất kỳ thiết bị nào trên sơ đồ để xem thông số chi tiết, cổng giao diện và tải CPU/RAM.</p>
          </div>
        </div>`;

      document.querySelectorAll(".topo-node").forEach((gEl) => {
        gEl.onclick = async () => {
          const id = gEl.dataset.id;
          const dev = await api(`/api/devices/${id}`);
          const ifaces = await api(`/api/devices/${id}/interfaces`);
          openModal(
            `Thiết bị: ${dev.hostname}`,
            `<div class="grid-2">
              <div><b>Mã tài sản:</b> ${esc(dev.asset_tag)}<br/><b>Chủng loại:</b> ${esc(dev.device_type)}<br/><b>Hãng / Model:</b> ${esc(dev.vendor)} ${esc(dev.model)}<br/><b>Hệ điều hành:</b> ${esc(dev.os_version)}</div>
              <div><b>IP quản lý:</b> <span class="mono">${esc(dev.management_ip)}</span><br/><b>Trạng thái:</b> ${statusBadge(dev.status)}<br/><b>Mức quan trọng:</b> ${statusBadge(dev.critical_level)}<br/><b>Vị trí:</b> ${esc(dev.location_name || "—")} (${esc(dev.rack_code || "—")})</div>
            </div>
            <h4 class="mt-12 mb-12">Danh sách cổng giao diện (${ifaces.items.length})</h4>
            <table><thead><tr><th>Cổng</th><th>Tốc độ</th><th>IP</th><th>Trạng thái</th><th>Mô tả</th></tr></thead><tbody>
              ${ifaces.items.map((f) => `<tr><td class="mono">${esc(f.name)}</td><td>${f.speed_mbps || "—"} Mbps</td><td class="mono">${esc(f.ip_address || "—")}</td><td>${statusBadge(f.oper_status)}</td><td>${esc(f.description || "")}</td></tr>`).join("")}
            </tbody></table>`
          );
        };
      });
    },

    async devices() {
      const [devRes, locRes, rackRes] = await Promise.all([api("/api/devices"), api("/api/locations"), api("/api/racks")]);
      const renderTable = (items) => {
        $("#dev-tbody").innerHTML = items
          .map(
            (d) => `<tr>
              <td><b>${esc(d.hostname)}</b><div class="text-muted mono">${esc(d.asset_tag)}</div></td>
              <td>${esc(d.device_type)}</td>
              <td>${esc(d.vendor || "")} ${esc(d.model || "")}</td>
              <td class="mono">${esc(d.management_ip)}</td>
              <td>${esc(d.location_name || "—")}<div class="text-muted">${esc(d.rack_code || "")}</div></td>
              <td>${statusBadge(d.status)}</td>
              <td>${statusBadge(d.critical_level)}</td>
              <td>
                <button class="btn btn-light btn-xs" data-act="view" data-id="${d.id}">Chi tiết</button>
                ${can("ENGINEER") ? `<button class="btn btn-light btn-xs" data-act="retire" data-id="${d.id}">Ngừng</button>` : ""}
              </td>
            </tr>`
          )
          .join("");
      };

      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Danh mục thiết bị hạ tầng mạng (${devRes.items.length})</h3>
            <div class="toolbar">
              <input id="dev-q" class="input" placeholder="Tìm hostname, IP, model..." />
              <select id="dev-st"><option value="">Tất cả trạng thái</option><option value="active">Hoạt động</option><option value="down">Mất kết nối</option><option value="maintenance">Bảo trì</option><option value="retired">Ngừng dùng</option></select>
              ${can("ENGINEER") ? `<button id="btn-add-dev" class="btn btn-primary btn-sm">+ Thêm thiết bị</button>` : ""}
            </div>
          </div>
          <div class="table-wrap"><table><thead><tr><th>Hostname / Mã TS</th><th>Loại</th><th>Hãng / Model</th><th>IP quản lý</th><th>Vị trí / Rack</th><th>Trạng thái</th><th>Quan trọng</th><th>Thao tác</th></tr></thead><tbody id="dev-tbody"></tbody></table></div>
        </div>`;

      renderTable(devRes.items);
      const reloadFilter = async () => {
        const q = encodeURIComponent($("#dev-q").value.trim());
        const st = encodeURIComponent($("#dev-st").value);
        const r = await api(`/api/devices?q=${q}&status=${st}`);
        renderTable(r.items);
      };
      $("#dev-q").oninput = reloadFilter;
      $("#dev-st").onchange = reloadFilter;

      if ($("#btn-add-dev")) {
        $("#btn-add-dev").onclick = () => {
          openModal(
            "Thêm thiết bị mạng mới",
            `<form id="f-dev">
              <div class="form-row">
                <div class="form-group"><label>Hostname *</label><input name="hostname" required placeholder="KMA-ACC-TA1-F3"/></div>
                <div class="form-group"><label>Mã tài sản *</label><input name="asset_tag" required placeholder="KMA-AST-025"/></div>
              </div>
              <div class="form-row">
                <div class="form-group"><label>Loại thiết bị *</label><select name="device_type">
                  <option value="ACCESS_SWITCH">ACCESS_SWITCH</option><option value="DISTRIBUTION_SWITCH">DISTRIBUTION_SWITCH</option>
                  <option value="CORE_SWITCH">CORE_SWITCH</option><option value="ROUTER">ROUTER</option>
                  <option value="FIREWALL">FIREWALL</option><option value="ACCESS_POINT">ACCESS_POINT</option><option value="SERVER">SERVER</option>
                </select></div>
                <div class="form-group"><label>IP quản lý *</label><input name="management_ip" required placeholder="10.10.10.60"/></div>
              </div>
              <div class="form-row">
                <div class="form-group"><label>Hãng sản xuất</label><input name="vendor" placeholder="Cisco"/></div>
                <div class="form-group"><label>Model</label><input name="model" placeholder="Catalyst 2960X"/></div>
              </div>
              <div class="form-row">
                <div class="form-group"><label>Tủ Rack</label><select name="rack_id">${rackRes.items.map((r) => `<option value="${r.id}">${esc(r.code)} - ${esc(r.location_name)}</option>`).join("")}</select></div>
                <div class="form-group"><label>Mức quan trọng</label><select name="critical_level"><option>MEDIUM</option><option>HIGH</option><option>CRITICAL</option><option>LOW</option></select></div>
              </div>
              <div class="form-group"><label>Ghi chú</label><textarea name="notes" rows="2"></textarea></div>
              <button class="btn btn-primary" type="submit">Lưu thiết bị</button>
            </form>`
          );
          $("#f-dev").onsubmit = async (e) => {
            e.preventDefault();
            const fd = Object.fromEntries(new FormData(e.target).entries());
            try {
              await api("/api/devices", { method: "POST", body: fd });
              closeModal();
              toast("Đã thêm thiết bị mới thành công", "success");
              VIEWS.devices();
            } catch (err) {
              toast(err.message, "error");
            }
          };
        };
      }

      $("#dev-tbody").onclick = async (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        const id = btn.dataset.id;
        if (btn.dataset.act === "view") {
          const [dev, met] = await Promise.all([api(`/api/devices/${id}`), api(`/api/monitoring/devices/${id}/metrics?hours=24`)]);
          const pts = (met.metrics || []).map((m, i) => `${i * 22},${100 - Math.min(100, m.cpu_pct || 0)}`).join(" ");
          openModal(
            `Chi tiết thiết bị: ${dev.hostname}`,
            `<p><b>IP:</b> <span class="mono">${esc(dev.management_ip)}</span> · <b>Trạng thái:</b> ${statusBadge(dev.status)} · <b>Model:</b> ${esc(dev.vendor)} ${esc(dev.model)}</p>
             <p class="mt-12"><b>Biểu đồ CPU 24 giờ gần nhất (%):</b></p>
             <svg viewBox="0 0 560 110" width="100%" height="110" style="background:#f8fafc;border:1px solid #dfe5ef;border-radius:6px;">
               <polyline fill="none" stroke="#b71c1c" stroke-width="2" points="${pts}"/>
             </svg>
             <p class="text-muted mt-12">${esc(dev.notes || "")}</p>`
          );
        } else if (btn.dataset.act === "retire") {
          if (!confirm("Xác nhận chuyển thiết bị sang trạng thái ngừng sử dụng (retired)?")) return;
          try {
            await api(`/api/devices/${id}`, { method: "DELETE" });
            toast("Đã ngừng sử dụng thiết bị", "success");
            VIEWS.devices();
          } catch (err) {
            toast(err.message, "error");
          }
        }
      };
    },

    async ipam() {
      const [vlans, util] = await Promise.all([api("/api/vlans"), api("/api/ipam/utilization")]);
      const subnets = util.items || [];
      let selectedSubnet = subnets[0] ? subnets[0].id : null;

      $("#view-container").innerHTML = `
        <div class="grid-2">
          <div class="card">
            <div class="card-header"><h3>Danh mục VLAN (${vlans.items.length})</h3>${can("ENGINEER") ? `<button id="btn-add-vlan" class="btn btn-primary btn-xs">+ Thêm VLAN</button>` : ""}</div>
            <div class="table-wrap"><table><thead><tr><th>VLAN ID</th><th>Tên VLAN</th><th>Đơn vị</th><th>Mô tả</th></tr></thead><tbody>
              ${vlans.items.map((v) => `<tr><td class="mono"><b>${v.vlan_number}</b></td><td>${esc(v.name)}</td><td>${esc(v.department || "")}</td><td class="text-muted">${esc(v.description || "")}</td></tr>`).join("")}
            </tbody></table></div>
          </div>
          <div class="card">
            <div class="card-header"><h3>Các dải mạng Subnet &amp; Tỷ lệ sử dụng</h3></div>
            <div class="table-wrap"><table><thead><tr><th>CIDR</th><th>Gateway</th><th>VLAN</th><th>Tỷ lệ dùng</th><th></th></tr></thead><tbody>
              ${subnets.map((s) => `<tr><td class="mono"><b>${esc(s.cidr)}</b></td><td class="mono">${esc(s.gateway || "")}</td><td class="mono">VLAN ${s.vlan_number}</td><td>${progressBar(s.utilization_pct, 70, 90)}</td><td><button class="btn btn-light btn-xs btn-open-sub" data-id="${s.id}">Xem IP</button></td></tr>`).join("")}
            </tbody></table></div>
          </div>
        </div>
        <div class="card">
          <div class="card-header">
            <h3 id="ip-grid-title">Bản đồ địa chỉ IP</h3>
            <div class="toolbar">
              ${can("OPERATOR", "ENGINEER") ? `<button id="btn-alloc-ip" class="btn btn-primary btn-sm">+ Cấp phát IP</button>` : ""}
            </div>
          </div>
          <div class="card-body" id="ip-grid-body">Chọn một subnet để xem danh sách IP.</div>
        </div>`;

      const loadSubnetIps = async (sid) => {
        selectedSubnet = sid;
        const res = await api(`/api/subnets/${sid}/ips`);
        const sub = res.subnet || subnets.find((s) => s.id === sid);
        const list = res.ips || res.items || [];
        $("#ip-grid-title").textContent = `Bản đồ địa chỉ IP — ${sub ? sub.cidr : ""} (${list.length} bản ghi)`;
        $("#ip-grid-body").innerHTML = `<div class="ip-grid">${list
          .map(
            (ip) => `<div class="ip-cell ${ip.status}" data-id="${ip.id}" data-status="${ip.status}" data-ip="${esc(ip.ip_address)}">
              <div class="ip-num mono">${esc(ip.ip_address)}</div>
              <div class="ip-host">${esc(ip.hostname || ip.device_hostname || (ip.status === "free" ? "Còn trống" : "Dự phòng"))}</div>
              <div style="margin-top:4px;">${statusBadge(ip.status)}</div>
            </div>`
          )
          .join("")}</div>`;

        document.querySelectorAll(".ip-cell").forEach((cell) => {
          cell.onclick = async () => {
            if (!can("OPERATOR", "ENGINEER") || cell.dataset.status === "free") return;
            if (!confirm(`Thu hồi địa chỉ IP ${cell.dataset.ip} về trạng thái trống?`)) return;
            try {
              await api(`/api/ipam/release/${cell.dataset.id}`, { method: "POST" });
              toast(`Đã thu hồi IP ${cell.dataset.ip}`, "success");
              loadSubnetIps(sid);
            } catch (err) {
              toast(err.message, "error");
            }
          };
        });
      };

      document.querySelectorAll(".btn-open-sub").forEach((b) => (b.onclick = () => loadSubnetIps(Number(b.dataset.id))));
      if (selectedSubnet) await loadSubnetIps(selectedSubnet);

      if ($("#btn-alloc-ip")) {
        $("#btn-alloc-ip").onclick = async () => {
          const nf = await api(`/api/ipam/next-free/${selectedSubnet}`);
          openModal(
            "Cấp phát địa chỉ IP mới",
            `<form id="f-ip">
              <div class="form-group"><label>Địa chỉ IP (gợi ý trống kế tiếp)</label><input name="ip_address" value="${esc(nf.ip_address || "")}" placeholder="Để trống để tự chọn"/></div>
              <div class="form-group"><label>Hostname *</label><input name="hostname" required placeholder="PC-PHONG-TH-05"/></div>
              <div class="form-group"><label>Địa chỉ MAC</label><input name="mac_address" placeholder="00:1A:2B:3C:4D:5E"/></div>
              <div class="form-group"><label>Đơn vị sử dụng</label><input name="assigned_to" placeholder="Khoa ATTT"/></div>
              <button class="btn btn-primary" type="submit">Xác nhận cấp phát</button>
            </form>`
          );
          $("#f-ip").onsubmit = async (e) => {
            e.preventDefault();
            const fd = Object.fromEntries(new FormData(e.target).entries());
            fd.subnet_id = selectedSubnet;
            try {
              await api("/api/ipam/allocate", { method: "POST", body: fd });
              closeModal();
              toast("Đã cấp phát IP thành công", "success");
              loadSubnetIps(selectedSubnet);
            } catch (err) {
              toast(err.message, "error");
            }
          };
        };
      }
    },

    async monitoring() {
      const [ov, al, rules] = await Promise.all([api("/api/monitoring/overview"), api("/api/alerts"), api("/api/alert-rules")]);
      const ovList = Array.isArray(ov.items) ? ov.items : (ov.devices || (ov.items && ov.items.devices) || []);
      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Cảnh báo hệ thống (${al.items.length})</h3>
            <div class="toolbar">
              ${can("OPERATOR", "ENGINEER") ? `<button id="btn-poll-now" class="btn btn-navy btn-sm">⟳ Thu thập telemetry ngay</button>` : ""}
            </div>
          </div>
          <div class="table-wrap"><table><thead><tr><th>Mức độ</th><th>Thiết bị</th><th>Cảnh báo</th><th>Giá trị</th><th>Trạng thái</th><th>Thời điểm</th><th>Thao tác</th></tr></thead><tbody id="al-tbody">
            ${al.items.map((a) => `<tr>
              <td>${statusBadge(a.severity)}</td>
              <td><b>${esc(a.device_hostname)}</b></td>
              <td>${esc(a.title)}<div class="text-muted">${esc(a.message || "")}</div></td>
              <td class="mono">${a.metric_value ?? "—"}</td>
              <td>${statusBadge(a.status)}</td>
              <td class="mono">${esc(a.created_at)}</td>
              <td>
                ${can("OPERATOR", "ENGINEER") && a.status === "open" ? `<button class="btn btn-light btn-xs" data-act="ack" data-id="${a.id}">Xác nhận</button>` : ""}
                ${can("OPERATOR", "ENGINEER") && a.status !== "resolved" ? `<button class="btn btn-success btn-xs" data-act="res" data-id="${a.id}">Đóng</button>` : ""}
                ${can("OPERATOR", "ENGINEER") && !a.ticket_code && a.status !== "resolved" ? `<button class="btn btn-primary btn-xs" data-act="tkt" data-id="${a.id}">Tạo phiếu</button>` : (a.ticket_code ? `<span class="badge badge-blue">${esc(a.ticket_code)}</span>` : "")}
              </td>
            </tr>`).join("")}
          </tbody></table></div>
        </div>
        <div class="grid-2">
          <div class="card">
            <div class="card-header"><h3>Thông số hiệu năng hiện tại (${ovList.length} thiết bị)</h3></div>
            <div class="table-wrap"><table><thead><tr><th>Thiết bị</th><th>CPU</th><th>RAM</th><th>Độ trễ</th><th>Mất gói</th><th>Trạng thái</th></tr></thead><tbody>
              ${ovList.map((m) => `<tr><td><b>${esc(m.hostname)}</b></td><td>${progressBar(m.cpu_pct || 0)}</td><td class="mono">${m.memory_pct ?? "—"}%</td><td class="mono">${m.latency_ms ?? "—"} ms</td><td class="mono">${m.packet_loss_pct ?? 0}%</td><td>${statusBadge(m.metric_status || m.status)}</td></tr>`).join("")}
            </tbody></table></div>
          </div>
          <div class="card">
            <div class="card-header"><h3>Luật cảnh báo ngưỡng (${rules.items.length})</h3></div>
            <div class="table-wrap"><table><thead><tr><th>Tên luật</th><th>Điều kiện</th><th>Mức độ</th><th>Trạng thái</th></tr></thead><tbody>
              ${rules.items.map((r) => `<tr><td>${esc(r.name)}</td><td class="mono">${esc(r.metric_type)} ${esc(r.operator)} ${r.threshold_value}</td><td>${statusBadge(r.severity)}</td><td>${r.is_enabled ? '<span class="badge badge-green">Bật</span>' : '<span class="badge badge-gray">Tắt</span>'}</td></tr>`).join("")}
            </tbody></table></div>
          </div>
        </div>`;

      if ($("#btn-poll-now")) {
        $("#btn-poll-now").onclick = async () => {
          try {
            const res = await api("/api/monitoring/poll", { method: "POST" });
            toast(`Đã thu thập telemetry cho ${res.collected || 0} thiết bị`, "success");
            VIEWS.monitoring();
          } catch (err) {
            toast(err.message, "error");
          }
        };
      }
      $("#al-tbody").onclick = async (e) => {
        const b = e.target.closest("button");
        if (!b) return;
        const id = b.dataset.id;
        try {
          if (b.dataset.act === "ack") await api(`/api/alerts/${id}/ack`, { method: "POST" });
          if (b.dataset.act === "res") await api(`/api/alerts/${id}/resolve`, { method: "POST" });
          if (b.dataset.act === "tkt") {
            const t = await api(`/api/alerts/${id}/create-ticket`, { method: "POST" });
            toast(`Đã tạo phiếu sự cố ${t.ticket_code}`, "success");
          }
          VIEWS.monitoring();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    },

    async incidents() {
      const [res, devs] = await Promise.all([
        api("/api/incidents"),
        STATE.user.role === "USER" ? Promise.resolve({ items: [] }) : api("/api/devices"),
      ]);
      const assignable = can("ENGINEER") ? (await api("/api/users/assignable")).items : [];

      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Danh sách phiếu sự cố (${res.items.length})</h3>
            ${STATE.user.role !== "LEADER" ? `<button id="btn-new-inc" class="btn btn-primary btn-sm">+ Tạo phiếu sự cố</button>` : ""}
          </div>
          <div class="table-wrap"><table><thead><tr><th>Mã phiếu</th><th>Tiêu đề</th><th>Thiết bị</th><th>Ưu tiên</th><th>Trạng thái</th><th>Người xử lý</th><th>Ngày tạo</th><th>Thao tác</th></tr></thead><tbody id="inc-tbody">
            ${res.items.map((t) => `<tr>
              <td class="mono"><b>${esc(t.ticket_code)}</b></td>
              <td>${esc(t.title)}</td>
              <td class="mono">${esc(t.device_hostname || "—")}</td>
              <td>${statusBadge(t.priority)}</td>
              <td>${statusBadge(t.status)}</td>
              <td>${esc(t.assignee_name || "Chưa giao")}</td>
              <td class="mono">${esc(t.created_at)}</td>
              <td><button class="btn btn-light btn-xs" data-id="${t.id}">Chi tiết / Xử lý</button></td>
            </tr>`).join("")}
          </tbody></table></div>
        </div>`;

      if ($("#btn-new-inc")) {
        $("#btn-new-inc").onclick = () => {
          openModal(
            "Tạo phiếu báo cáo sự cố mạng",
            `<form id="f-inc">
              <div class="form-group"><label>Tiêu đề sự cố *</label><input name="title" required placeholder="Mất kết nối mạng phòng học..."/></div>
              <div class="form-row">
                <div class="form-group"><label>Mức ưu tiên</label><select name="priority"><option>MEDIUM</option><option>HIGH</option><option>URGENT</option><option>LOW</option></select></div>
                ${devs.items.length ? `<div class="form-group"><label>Thiết bị liên quan</label><select name="device_id"><option value="">-- Không chọn --</option>${devs.items.map((d) => `<option value="${d.id}">${esc(d.hostname)}</option>`).join("")}</select></div>` : ""}
              </div>
              <div class="form-group"><label>Mô tả chi tiết</label><textarea name="description" rows="3"></textarea></div>
              <button class="btn btn-primary" type="submit">Gửi phiếu sự cố</button>
            </form>`
          );
          $("#f-inc").onsubmit = async (e) => {
            e.preventDefault();
            const fd = Object.fromEntries(new FormData(e.target).entries());
            if (!fd.device_id) delete fd.device_id;
            try {
              const t = await api("/api/incidents", { method: "POST", body: fd });
              closeModal();
              toast(`Đã tạo phiếu ${t.ticket_code}`, "success");
              VIEWS.incidents();
            } catch (err) {
              toast(err.message, "error");
            }
          };
        };
      }

      $("#inc-tbody").onclick = async (e) => {
        const b = e.target.closest("button");
        if (!b) return;
        const t = await api(`/api/incidents/${b.dataset.id}`);
        const actions = [];
        if (can("ENGINEER") && !["resolved", "closed"].includes(t.status)) {
          actions.push(`<div class="toolbar mt-12">
            <select id="sel-assign">${assignable.map((u) => `<option value="${u.id}" ${u.id === t.assignee_id ? "selected" : ""}>${esc(u.full_name)} (${esc(u.role)})</option>`).join("")}</select>
            <button id="btn-do-assign" class="btn btn-navy btn-sm">Phân công</button>
          </div>`);
        }
        if (can("OPERATOR", "ENGINEER") && t.allowed_transitions && t.allowed_transitions.length) {
          actions.push(`<div class="form-group mt-12"><label>Ghi chú xử lý (bắt buộc khi chuyển sang Đã xử lý)</label><input id="inp-res-note" value="${esc(t.resolution_notes || "")}" placeholder="Nhập biện pháp khắc phục..."/></div>
            <div class="toolbar">${t.allowed_transitions.map((st) => `<button class="btn btn-primary btn-sm btn-trans" data-st="${st}">Chuyển → ${esc(st)}</button>`).join("")}</div>`);
        }
        openModal(
          `Phiếu sự cố ${t.ticket_code}`,
          `<p><b>Tiêu đề:</b> ${esc(t.title)}<br/><b>Trạng thái:</b> ${statusBadge(t.status)} · <b>Ưu tiên:</b> ${statusBadge(t.priority)} · <b>Người xử lý:</b> ${esc(t.assignee_name || "Chưa giao")}</p>
           <p class="mt-12">${esc(t.description || "")}</p>
           ${actions.join("")}
           <h4 class="mt-12 mb-12">Lịch sử xử lý</h4>
           <ul>${(t.timeline || []).map((ev) => `<li style="margin-bottom:4px;"><span class="mono text-muted">${esc(ev.time)}</span> — <b>${esc(ev.actor)}</b>: ${esc(ev.text)}</li>`).join("")}</ul>`
        );
        if ($("#btn-do-assign")) {
          $("#btn-do-assign").onclick = async () => {
            try {
              await api(`/api/incidents/${t.id}/assign`, { method: "POST", body: { assignee_id: Number($("#sel-assign").value) } });
              closeModal();
              toast("Đã phân công xử lý", "success");
              VIEWS.incidents();
            } catch (err) {
              toast(err.message, "error");
            }
          };
        }
        document.querySelectorAll(".btn-trans").forEach((btn) => {
          btn.onclick = async () => {
            try {
              await api(`/api/incidents/${t.id}/status`, { method: "POST", body: { status: btn.dataset.st, resolution_notes: $("#inp-res-note").value } });
              closeModal();
              toast("Đã cập nhật trạng thái phiếu", "success");
              VIEWS.incidents();
            } catch (err) {
              toast(err.message, "error");
            }
          };
        });
      };
    },

    async maintenance() {
      const [res, devs] = await Promise.all([api("/api/maintenance"), api("/api/devices")]);
      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Kế hoạch bảo trì thiết bị mạng (${res.items.length})</h3>
            ${can("ENGINEER") ? `<button id="btn-new-maint" class="btn btn-primary btn-sm">+ Lập lịch bảo trì</button>` : ""}
          </div>
          <div class="table-wrap"><table><thead><tr><th>Tiêu đề</th><th>Thiết bị</th><th>Kỹ thuật viên</th><th>Bắt đầu</th><th>Kết thúc</th><th>Trạng thái</th><th>Thao tác</th></tr></thead><tbody id="m-tbody">
            ${res.items.map((m) => `<tr>
              <td><b>${esc(m.title)}</b><div class="text-muted">${esc(m.notes || "")}</div></td>
              <td class="mono">${esc(m.device_hostname)}</td>
              <td>${esc(m.technician_name)}</td>
              <td class="mono">${esc(m.scheduled_start)}</td>
              <td class="mono">${esc(m.scheduled_end)}</td>
              <td>${statusBadge(m.status)}</td>
              <td>
                ${can("ENGINEER") && m.status === "planned" ? `<button class="btn btn-navy btn-xs" data-st="in_progress" data-id="${m.id}">Bắt đầu</button>` : ""}
                ${can("ENGINEER") && m.status === "in_progress" ? `<button class="btn btn-success btn-xs" data-st="completed" data-id="${m.id}">Hoàn tất</button>` : ""}
              </td>
            </tr>`).join("")}
          </tbody></table></div>
        </div>`;

      if ($("#btn-new-maint")) {
        $("#btn-new-maint").onclick = () => {
          openModal(
            "Lập lịch bảo trì thiết bị",
            `<form id="f-m">
              <div class="form-group"><label>Nội dung bảo trì *</label><input name="title" required placeholder="Bảo trì định kỳ..."/></div>
              <div class="form-group"><label>Thiết bị *</label><select name="device_id">${devs.items.map((d) => `<option value="${d.id}">${esc(d.hostname)}</option>`).join("")}</select></div>
              <div class="form-row">
                <div class="form-group"><label>Bắt đầu *</label><input name="scheduled_start" type="datetime-local" required/></div>
                <div class="form-group"><label>Kết thúc *</label><input name="scheduled_end" type="datetime-local" required/></div>
              </div>
              <div class="form-group"><label>Ghi chú</label><textarea name="notes" rows="2"></textarea></div>
              <button class="btn btn-primary" type="submit">Lưu lịch bảo trì</button>
            </form>`
          );
          $("#f-m").onsubmit = async (e) => {
            e.preventDefault();
            const fd = Object.fromEntries(new FormData(e.target).entries());
            try {
              await api("/api/maintenance", { method: "POST", body: fd });
              closeModal();
              toast("Đã tạo lịch bảo trì", "success");
              VIEWS.maintenance();
            } catch (err) {
              toast(err.message, "error");
            }
          };
        };
      }
      $("#m-tbody").onclick = async (e) => {
        const b = e.target.closest("button");
        if (!b) return;
        try {
          await api(`/api/maintenance/${b.dataset.id}/status`, { method: "POST", body: { status: b.dataset.st } });
          toast("Đã cập nhật trạng thái bảo trì", "success");
          VIEWS.maintenance();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    },

    async backups() {
      const devs = (await api("/api/devices")).items;
      const defaultDev = devs.find((d) => d.hostname === "KMA-CORE-SW-01") || devs[0];
      let currentDevId = defaultDev ? defaultDev.id : null;

      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header">
            <h3>Sao lưu, Kiểm tra toàn vẹn SHA-256 &amp; So sánh cấu hình</h3>
            <div class="toolbar">
              <select id="bk-dev">${devs.map((d) => `<option value="${d.id}" ${d.id === currentDevId ? "selected" : ""}>${esc(d.hostname)} (${esc(d.management_ip)})</option>`).join("")}</select>
              ${can("OPERATOR", "ENGINEER") ? `<button id="btn-new-bk" class="btn btn-primary btn-sm">+ Chụp sao lưu mới</button>` : ""}
            </div>
          </div>
          <div class="table-wrap"><table><thead><tr><th>Phiên bản</th><th>Thời điểm</th><th>Người tạo</th><th>Toàn vẹn SHA-256</th><th>Ghi chú</th><th>Thao tác</th></tr></thead><tbody id="bk-tbody"></tbody></table></div>
        </div>
        <div class="card" id="diff-card">
          <div class="card-header"><h3 id="diff-title">So sánh cấu hình (Side-by-Side Diff)</h3></div>
          <div class="card-body" id="diff-body"><span class="text-muted">Chọn thiết bị có từ 2 bản sao lưu trở lên để xem so sánh.</span></div>
        </div>`;

      const loadBackups = async (did) => {
        currentDevId = did;
        const res = await api(`/api/devices/${did}/backups`);
        const list = res.items || [];
        $("#bk-tbody").innerHTML =
          list
            .map(
              (b) => `<tr>
                <td class="mono"><b>${esc(b.version_tag)}</b></td>
                <td class="mono">${esc(b.created_at)}</td>
                <td>${esc(b.created_by_name)}</td>
                <td>${b.integrity_ok ? '<span class="badge badge-green">✓ Toàn vẹn</span>' : '<span class="badge badge-red">✕ Sai lệch</span>'} <span class="mono text-muted">${esc(b.checksum_sha256.slice(0, 10))}…</span></td>
                <td>${esc(b.notes || "")}</td>
                <td>${can("ENGINEER") ? `<button class="btn btn-light btn-xs btn-restore" data-id="${b.id}">Khôi phục</button>` : ""}</td>
              </tr>`
            )
            .join("") || '<tr><td colspan="6" class="text-muted">Chưa có bản sao lưu nào cho thiết bị này.</td></tr>';

        if (list.length >= 2) {
          const d = await api(`/api/backups/diff?a=${list[1].id}&b=${list[0].id}`);
          $("#diff-title").textContent = `So sánh ${d.a.version_tag} → ${d.b.version_tag} (+${d.stats.added} dòng thêm, -${d.stats.removed} dòng xóa)`;
          $("#diff-body").innerHTML = `<table class="diff-table"><tbody>${d.rows
            .map((r) => {
              const lc = r.type === "del" || r.type === "change" ? "diff-del" : "";
              const rc = r.type === "add" || r.type === "change" ? "diff-add" : "";
              return `<tr><td class="diff-no">${r.left_no || ""}</td><td class="${lc}">${esc(r.left)}</td><td class="diff-no">${r.right_no || ""}</td><td class="${rc}">${esc(r.right)}</td></tr>`;
            })
            .join("")}</tbody></table>`;
        } else {
          $("#diff-body").innerHTML = `<span class="text-muted">Cần tối thiểu 2 phiên bản để so sánh.</span>`;
        }
      };

      $("#bk-dev").onchange = (e) => loadBackups(Number(e.target.value));
      if ($("#btn-new-bk")) {
        $("#btn-new-bk").onclick = async () => {
          const notes = prompt("Nhập ghi chú cho bản sao lưu mới:", "Sao lưu cấu hình trước khi thay đổi");
          if (notes === null) return;
          try {
            await api(`/api/devices/${currentDevId}/backups`, { method: "POST", body: { notes } });
            toast("Đã tạo bản sao lưu kèm mã băm SHA-256", "success");
            loadBackups(currentDevId);
          } catch (err) {
            toast(err.message, "error");
          }
        };
      }
      $("#bk-tbody").onclick = async (e) => {
        const b = e.target.closest(".btn-restore");
        if (!b) return;
        if (!confirm("Khôi phục cấu hình từ phiên bản này (tạo phiên bản mới đánh dấu restore)?")) return;
        try {
          await api(`/api/backups/${b.dataset.id}/restore`, { method: "POST" });
          toast("Đã khôi phục cấu hình thành công", "success");
          loadBackups(currentDevId);
        } catch (err) {
          toast(err.message, "error");
        }
      };
      if (currentDevId) await loadBackups(currentDevId);
    },

    async reports() {
      const rep = await api("/api/reports/summary");
      $("#view-container").innerHTML = `
        <div class="kpi-grid">
          <div class="kpi-card green"><div class="kpi-label">Thiết bị đạt chuẩn SLA</div><div class="kpi-value">${rep.sla_met_count} / ${rep.sla_total_devices}</div><div class="kpi-sub">Ngưỡng 99.5% (Core) / 98% (Access)</div></div>
          <div class="kpi-card blue"><div class="kpi-label">MTTR trung bình</div><div class="kpi-value">${rep.mttr_hours} giờ</div><div class="kpi-sub">Thời gian khắc phục sự cố trung bình</div></div>
          <div class="kpi-card"><div class="kpi-label">Uptime toàn hệ thống</div><div class="kpi-value">${rep.dashboard.monitoring.uptime_pct}%</div><div class="kpi-sub">Chu kỳ 30 ngày gần nhất</div></div>
        </div>
        <div class="card">
          <div class="card-header">
            <h3>Xuất báo cáo dữ liệu (CSV UTF-8)</h3>
            <div class="toolbar">
              <a class="btn btn-light btn-sm" href="/api/reports/export/devices.csv">⬇ Thiết bị</a>
              <a class="btn btn-light btn-sm" href="/api/reports/export/ips.csv">⬇ Địa chỉ IP</a>
              <a class="btn btn-light btn-sm" href="/api/reports/export/alerts.csv">⬇ Cảnh báo</a>
              <a class="btn btn-light btn-sm" href="/api/reports/export/incidents.csv">⬇ Sự cố</a>
              ${can("LEADER") ? `<a class="btn btn-light btn-sm" href="/api/reports/export/audit.csv">⬇ Kiểm toán</a>` : ""}
            </div>
          </div>
          <div class="table-wrap"><table><thead><tr><th>Thiết bị</th><th>Loại</th><th>Quan trọng</th><th>Số mẫu</th><th>Độ sẵn sàng (%)</th><th>Mục tiêu SLA</th><th>Kết quả</th></tr></thead><tbody>
            ${rep.sla_devices.map((d) => `<tr>
              <td><b>${esc(d.hostname)}</b></td><td>${esc(d.device_type)}</td><td>${statusBadge(d.critical_level)}</td>
              <td class="mono">${d.ok_samples}/${d.total_samples}</td>
              <td>${progressBar(d.availability_pct, 99.5, 99.9)}</td>
              <td class="mono">${d.sla_target_pct}%</td>
              <td>${d.sla_met ? '<span class="badge badge-green">Đạt SLA</span>' : '<span class="badge badge-red">Chưa đạt</span>'}</td>
            </tr>`).join("")}
          </tbody></table></div>
        </div>`;
    },

    async users() {
      const res = await api("/api/users");
      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header"><h3>Quản lý tài khoản &amp; Phân quyền RBAC (${res.items.length})</h3><button id="btn-add-u" class="btn btn-primary btn-sm">+ Thêm người dùng</button></div>
          <div class="table-wrap"><table><thead><tr><th>Tài khoản</th><th>Họ tên</th><th>Email</th><th>Vai trò</th><th>Đơn vị</th><th>Trạng thái</th><th>Thao tác</th></tr></thead><tbody id="u-tbody">
            ${res.items.map((u) => `<tr>
              <td class="mono"><b>${esc(u.username)}</b></td><td>${esc(u.full_name)}</td><td>${esc(u.email || "")}</td>
              <td><span class="badge badge-blue">${esc(ROLE_LABELS[u.role] || u.role)}</span></td>
              <td>${esc(u.department || "")}</td>
              <td>${u.is_active ? '<span class="badge badge-green">Hoạt động</span>' : '<span class="badge badge-red">Bị khóa</span>'}</td>
              <td><button class="btn btn-light btn-xs btn-tog" data-id="${u.id}">${u.is_active ? "Khóa" : "Mở khóa"}</button></td>
            </tr>`).join("")}
          </tbody></table></div>
        </div>`;
      $("#btn-add-u").onclick = () => {
        openModal(
          "Tạo tài khoản mới",
          `<form id="f-u">
            <div class="form-row"><div class="form-group"><label>Username *</label><input name="username" required/></div><div class="form-group"><label>Mật khẩu *</label><input name="password" type="password" required minlength="6"/></div></div>
            <div class="form-row"><div class="form-group"><label>Họ tên *</label><input name="full_name" required/></div><div class="form-group"><label>Vai trò *</label><select name="role"><option>OPERATOR</option><option>ENGINEER</option><option>LEADER</option><option>USER</option><option>ADMIN</option></select></div></div>
            <div class="form-row"><div class="form-group"><label>Email</label><input name="email"/></div><div class="form-group"><label>Đơn vị</label><input name="department"/></div></div>
            <button class="btn btn-primary" type="submit">Tạo tài khoản</button>
          </form>`
        );
        $("#f-u").onsubmit = async (e) => {
          e.preventDefault();
          try {
            await api("/api/users", { method: "POST", body: Object.fromEntries(new FormData(e.target).entries()) });
            closeModal();
            toast("Đã tạo tài khoản mới", "success");
            VIEWS.users();
          } catch (err) {
            toast(err.message, "error");
          }
        };
      };
      $("#u-tbody").onclick = async (e) => {
        const b = e.target.closest(".btn-tog");
        if (!b) return;
        try {
          await api(`/api/users/${b.dataset.id}/toggle`, { method: "POST" });
          toast("Đã cập nhật trạng thái tài khoản", "success");
          VIEWS.users();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    },

    async audit() {
      const res = await api("/api/audit-logs?limit=150");
      $("#view-container").innerHTML = `
        <div class="card">
          <div class="card-header"><h3>Nhật ký kiểm toán hệ thống (${res.items.length} bản ghi gần nhất)</h3></div>
          <div class="table-wrap"><table><thead><tr><th>Thời điểm</th><th>Tài khoản</th><th>Hành động</th><th>Đối tượng</th><th>IP nguồn</th><th>Chi tiết</th></tr></thead><tbody>
            ${res.items.map((l) => `<tr><td class="mono">${esc(l.created_at)}</td><td><b>${esc(l.username)}</b></td><td class="mono">${esc(l.action)}</td><td class="mono">${esc(l.entity_type || "")}${l.entity_id ? "#" + esc(l.entity_id) : ""}</td><td class="mono">${esc(l.ip_address || "")}</td><td>${esc(l.details || "")}</td></tr>`).join("")}
          </tbody></table></div>
        </div>`;
    },
  };

  // --- Bootstrap ---
  function bindEvents() {
    document.querySelectorAll(".chip").forEach((c) => {
      c.onclick = () => {
        $("#login-username").value = c.dataset.u;
        $("#login-password").value = c.dataset.p;
      };
    });

    $("#login-form").onsubmit = async (e) => {
      e.preventDefault();
      $("#login-error").classList.add("hidden");
      try {
        const res = await api("/api/auth/login", {
          method: "POST",
          body: { username: $("#login-username").value.trim(), password: $("#login-password").value },
        });
        STATE.user = res.user;
        toast(`Xin chào ${res.user.full_name}`, "success");
        showApp();
      } catch (err) {
        $("#login-error").textContent = err.message;
        $("#login-error").classList.remove("hidden");
      }
    };

    $("#logout-btn").onclick = async () => {
      await api("/api/auth/logout", { method: "POST" }).catch(() => {});
      STATE.user = null;
      showLogin();
    };
    $("#refresh-btn").onclick = () => navigate(STATE.route);
    $("#modal-close").onclick = closeModal;
    $("#modal-backdrop").onclick = (e) => {
      if (e.target.id === "modal-backdrop") closeModal();
    };
    window.addEventListener("hashchange", () => {
      const r = (location.hash || "").replace(/^#\/?/, "").split("?")[0];
      if (STATE.user && r && r !== "login" && r !== STATE.route) navigate(r);
    });
  }

  async function init() {
    bindEvents();
    try {
      const res = await api("/api/auth/me");
      STATE.user = res.user;
      showApp();
    } catch {
      showLogin();
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
