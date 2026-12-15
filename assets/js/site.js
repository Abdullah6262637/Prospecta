/* Otonom Sistemleri: ortak betik
   Sunucu yok: haberler, duyurular ve üyeler tarayıcının localStorage alanında tutulur. */
(function () {
  "use strict";

  var KEY_POSTS = "os.posts.v2";
  var KEY_MEMBERS = "os.members.v1";
  var MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
  var ARROW = '<svg viewBox="0 0 22 12" aria-hidden="true"><path d="M0 5h18.2L14 .8 15.2 0 21.6 6 15.2 12 14 11.2 18.2 7H0z" fill="currentColor"/></svg>';

  var SEED = [
    { id: "s1", type: "haber", featured: true, date: "2026-12-11",
      title: "Kar altında 40 kilometre: rotayı kendisi çizdi",
      summary: "Teslimat aracımız kış testini insan müdahalesi olmadan tamamladı.",
      body: "Araç, kapanan iki yolu sensör verisiyle fark edip rotayı yeniden hesapladı.\n\nTest boyunca güvenlik sürücüsü hiç direksiyona dokunmadı." },
    { id: "s2", type: "haber", featured: true, date: "2026-12-04",
      title: "Lidar yerine iki kamera: ilk sonuçlar",
      summary: "Düşük maliyetli stereo kamerayla lidar seviyesine yaklaştık.",
      body: "Kapalı alan denemelerinde hata payı yüzde 3'ün altında kaldı.\n\nSıradaki adım yağmur ve gece sürüşü." },
    { id: "s3", type: "haber", featured: true, date: "2026-11-27",
      title: "Beş İHA tek komutla iniş yaptı",
      summary: "Merkezi kontrolcü olmadan, birbirleriyle konuşarak.",
      body: "Her İHA yalnızca en yakın iki komşusunun konumunu biliyor. İniş sırası bu bilgiden kendiliğinden çıkıyor." },
    { id: "s4", type: "haber", featured: false, date: "2026-11-12",
      title: "Rota planlayıcımız açık kaynak oldu",
      summary: "Saha testlerinde kullandığımız planlayıcı artık herkese açık.",
      body: "Depoda simülasyon senaryoları ve örnek haritalar da var." },
    { id: "s5", type: "duyuru", featured: false, date: "2026-12-20",
      title: "Atölye: ROS 2 ile ilk otonom robot",
      summary: "İstanbul, 14.00. Üyelere ücretsiz.",
      body: "Kendi bilgisayarını getir. Kurulum yönergesi kayıttan sonra e-postayla gelecek." },
    { id: "s6", type: "duyuru", featured: false, date: "2026-12-31",
      title: "2027 saha takımı başvuruları açık",
      summary: "Son gün 31 Aralık.",
      body: "Seçilen ekip mart–ekim döneminde üç saha testinde görev alacak." },
    { id: "s7", type: "duyuru", featured: false, date: "2026-12-16",
      title: "Simülasyon sunucusu bu gece bakımda",
      summary: "23.00–02.00 arası kapalı.",
      body: "Kayıtlı oturumlar korunacak." }
  ];

  function read(key, fb) { try { var v = JSON.parse(localStorage.getItem(key)); return v == null ? fb : v; } catch (e) { return fb; } }
  function write(key, val) { try { localStorage.setItem(key, JSON.stringify(val)); return true; } catch (e) { return false; } }
  function posts() {
    var p = read(KEY_POSTS, null);
    if (!Array.isArray(p)) { p = SEED.slice(); write(KEY_POSTS, p); }
    return p.slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
  }
  function members() { var m = read(KEY_MEMBERS, []); return Array.isArray(m) ? m : []; }

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function parts(iso) { var d = (iso || "").split("-"); return { y: +d[0], m: +d[1] - 1, d: +d[2] }; }
  function longDate(iso) { var p = parts(iso); return p.d + " " + MONTHS[p.m] + " " + p.y; }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function $(s, r) { return (r || document).querySelector(s); }
  function link(p) { return "haber.html?id=" + encodeURIComponent(p.id); }
  function today() { var d = new Date(); return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate()); }

  /* ---------- Sahne: logonun büyütülmüş hali ----------
     Lacivert alan bıçak kavsiyle kesilir; altta C halkası ve A bacakları durur.
     Aynı sahnenin farklı kadrajları sitenin bütün görsellerini oluşturur. */
  var C = { cx: 1020, cy: 560, R: 300, r: 185 };
  function ringPath(cx, cy, R, r, from, to) {
    var a0 = from * Math.PI / 180, a1 = to * Math.PI / 180;
    function pt(rad, a) { return (cx + rad * Math.cos(a)).toFixed(1) + " " + (cy + rad * Math.sin(a)).toFixed(1); }
    return "M" + pt(R, a0) + "A" + R + " " + R + " 0 1 1 " + pt(R, a1) + "L" + pt(r, a1) + "A" + r + " " + r + " 0 1 0 " + pt(r, a0) + "Z";
  }
  var BLADE = "M40 905Q720 445 1640 78Q740 505 40 905Z";
  var SCENE =
    '<rect x="-400" y="-400" width="2400" height="1700" fill="#F4F4F2"/>' +
    '<path d="' + ringPath(C.cx, C.cy, C.R, C.r, 50, 320) + '" fill="#06101A"/>' +
    '<path d="M1345 240H1440L1645 860H1525Z" fill="#06101A"/>' +
    '<path d="M1300 290L1372 375L1195 860H1075Z" fill="#06101A"/>' +
    '<path d="M-40 900Q700 420 1640 60V96Q752 522 30 924Z" fill="#F4F4F2"/>' +
    '<path d="' + BLADE + '" fill="#63676C"/>' +
    '<path d="M-400 -400H2000V60H1640Q700 420 -40 900V1300H-400Z" fill="#06101A"/>';
  function scene(vb, bg) {
    var body = bg ? SCENE.split("#F4F4F2").join(bg) : SCENE;
    return '<svg viewBox="' + vb + '" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">' + body + "</svg>";
  }
  var CROPS = ["600 200 640 480", "1150 120 480 360", "40 330 760 570", "880 460 560 420"];
  function shot(seed, i) {
    var k = typeof i === "number" ? i : hash(String(seed)) % CROPS.length;
    return '<div class="shot">' + scene(CROPS[k % CROPS.length], "#E4E4E1") + "</div>";
  }
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

  var EDGE = '<svg class="band__edge" viewBox="0 0 1600 160" preserveAspectRatio="none" aria-hidden="true" focusable="false">' +
    '<path d="M0 0H1600V6Q620 40 0 150Z" fill="#06101A"/>' +
    '<path d="M60 162Q640 64 1600 22Q660 104 60 162Z" fill="#63676C"/></svg>';

  /* ---------- Üst ve alt ---------- */
  function chrome() {
    var page = document.body.getAttribute("data-page");
    var cur = function (p) { return page === p ? ' aria-current="page"' : ""; };
    var head = $("[data-top]");
    if (head) {
      head.className = "top";
      head.innerHTML = '<div class="wrap">' +
        '<a class="top__logo" href="index.html" aria-label="Otonom Sistemleri ana sayfa"><img src="assets/img/logo-acik.svg" alt="Otonom Sistemleri" width="420" height="207"></a>' +
        '<button class="top__toggle" type="button" aria-expanded="false" aria-controls="nav">Menü</button>' +
        '<nav id="nav" aria-label="Ana menü">' +
        '<a href="haberler.html"' + cur("haberler") + ">Haberler</a>" +
        '<a href="yayin-ekle.html"' + cur("ekle") + ">Yayın ekle</a>" +
        '<a class="cut cut--paper" href="uye-ol.html"' + cur("uye") + ">Üye ol</a></nav></div>";
      var t = $(".top__toggle", head);
      t.addEventListener("click", function () {
        var open = head.classList.toggle("is-open");
        t.setAttribute("aria-expanded", open ? "true" : "false");
        t.textContent = open ? "Kapat" : "Menü";
      });
    }
    var band = $("[data-band]");
    if (band) {
      band.className = "band";
      band.innerHTML = '<div class="wrap"><h1 class="wide">' + esc(band.getAttribute("data-band")) + "</h1></div>" + EDGE;
    }
    var hero = $("[data-hero]");
    if (hero) {
      hero.insertAdjacentHTML("beforeend",
        '<div class="hero__art hero__art--d">' + scene("0 0 1600 900") + "</div>" +
        '<div class="hero__art hero__art--m">' + scene("600 20 900 900") + "</div>");
    }
    var foot = $("[data-foot]");
    if (foot) {
      var join = foot.hasAttribute("data-join");
      foot.className = "roof" + (join ? "" : " roof--plain");
      foot.innerHTML = '<div class="roof__in">' +
        (join ? '<div class="join wrap"><h2 class="wide">Ekibe katıl</h2><a class="cut cut--paper" href="uye-ol.html">Üye ol ' + ARROW + "</a></div>" : "") +
        '<div class="foot wrap"><img src="assets/img/logo-acik.svg" alt="Otonom Sistemleri" width="420" height="207">' +
        '<nav aria-label="Alt menü"><a href="haberler.html">Haberler</a><a href="uye-ol.html">Üye ol</a><a href="mailto:iletisim@otonomsistemleri.org">İletişim</a></nav></div></div>';
    }
  }

  function shortDate(iso) { var p = parts(iso); return p.d + " " + MONTHS[p.m].slice(0, 3); }
  function row(p) {
    return '<a href="' + link(p) + '"><time datetime="' + esc(p.date) + '">' + longDate(p.date) + "</time><h3>" + esc(p.title) + "</h3></a>";
  }

  var pages = {};

  pages.home = function () {
    var all = posts();
    var feat = all.filter(function (p) { return p.featured; }).slice(0, 3);
    var ann = all.filter(function (p) { return p.type === "duyuru"; }).slice(0, 3);
    $("[data-featured]").innerHTML = feat.length ? feat.map(function (p, i) {
      return '<a href="' + link(p) + '">' + shot(p.id, i) + "<h3>" + esc(p.title) + "</h3></a>";
    }).join("") : '<p class="empty">Henüz öne çıkan yayın yok.</p>';
    $("[data-board]").innerHTML = (ann.length ? ann.map(function (p) {
      return '<a href="' + link(p) + '"><time datetime="' + esc(p.date) + '">' + shortDate(p.date) + "</time><h3>" + esc(p.title) + "</h3></a>";
    }).join("") : '<p class="empty">Şu an duyuru yok.</p>') + '<a class="more" href="haberler.html?tur=duyuru">Tüm duyurular</a>';
  };

  pages.haberler = function () {
    var all = posts();
    var state = { type: new URLSearchParams(location.search).get("tur") || "hepsi", q: "" };
    var tabs = document.querySelectorAll("[data-filter]");
    function norm(s) { return String(s).toLocaleLowerCase("tr-TR"); }
    function draw() {
      tabs.forEach(function (t) { t.setAttribute("aria-pressed", t.getAttribute("data-filter") === state.type ? "true" : "false"); });
      var q = norm(state.q.trim());
      var list = all.filter(function (p) {
        return (state.type === "hepsi" || p.type === state.type) && (!q || norm(p.title + " " + p.summary).indexOf(q) !== -1);
      });
      $("[data-list]").innerHTML = list.length ? list.map(row).join("") : '<p class="empty">Sonuç yok.</p>';
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { state.type = t.getAttribute("data-filter"); draw(); }); });
    $("[data-search]").addEventListener("input", function (e) { state.q = e.target.value; draw(); });
    draw();
  };

  pages.haber = function () {
    var id = new URLSearchParams(location.search).get("id");
    var p = posts().filter(function (x) { return x.id === id; })[0];
    var band = $("[data-band]"), root = $("[data-article]");
    if (!p) {
      document.title = "Bulunamadı | Otonom Sistemleri";
      $("h1", band).textContent = "Bu yayın bulunamadı";
      root.innerHTML = '<a class="more" href="haberler.html">Haberlere dön</a>';
      return;
    }
    document.title = p.title + " | Otonom Sistemleri";
    $("h1", band).textContent = p.title;
    var prose = String(p.body || "").split(/\n\s*\n/).map(function (s) { return "<p>" + esc(s).replace(/\n/g, "<br>") + "</p>"; }).join("");
    root.innerHTML = '<div class="article"><div><time datetime="' + esc(p.date) + '">' + longDate(p.date) + "</time>" +
      '<p class="lede">' + esc(p.summary) + "</p>" + prose +
      '<a class="more" href="haberler.html">Tüm haberler</a></div>' + shot(p.id) + "</div>";
  };

  function setErr(form, name, msg) {
    var el = form.querySelector('[data-err="' + name + '"]');
    if (el) el.textContent = msg || "";
    var input = form.elements[name];
    if (input && input.setAttribute && !input.length) input.setAttribute("aria-invalid", msg ? "true" : "false");
  }
  function focusFirstErr(form) {
    var e = Array.prototype.filter.call(form.querySelectorAll("[data-err]"), function (n) { return n.textContent; })[0];
    var f = e && e.parentNode.querySelector("input, textarea");
    if (f) f.focus();
  }
  function clearOnEdit(form) {
    ["input", "change"].forEach(function (ev) { form.addEventListener(ev, function (e) { if (e.target.name) setErr(form, e.target.name, ""); }); });
  }
  function side(i) {
    var s = $("[data-side]");
    if (s) s.innerHTML = '<div class="shot">' + scene(i === 0 ? "1130 160 470 627" : "720 200 470 627", "#E4E4E1") + "</div>";
  }

  pages.ekle = function () {
    var form = $("[data-post-form]");
    clearOnEdit(form); side(1);
    function drawManage() {
      $("[data-manage]").innerHTML = posts().map(function (p) {
        return '<div class="manage__row"><a href="' + link(p) + '">' + esc(p.title) + "</a>" +
          '<button class="textbtn" type="button" data-feat="' + esc(p.id) + '">' + (p.featured ? "Öne çıkarma" : "Öne çıkar") + "</button>" +
          '<button class="textbtn" type="button" data-del="' + esc(p.id) + '">Sil</button></div>';
      }).join("") || '<p class="empty">Yayın yok.</p>';
    }
    $("[data-manage]").addEventListener("click", function (e) {
      var del = e.target.getAttribute("data-del"), ft = e.target.getAttribute("data-feat");
      if (!del && !ft) return;
      var list = posts();
      if (del) {
        var it = list.filter(function (p) { return p.id === del; })[0];
        if (!it || !confirm("“" + it.title + "” silinsin mi?")) return;
        list = list.filter(function (p) { return p.id !== del; });
      } else list.forEach(function (p) { if (p.id === ft) p.featured = !p.featured; });
      write(KEY_POSTS, list); drawManage();
    });
    drawManage();
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var title = el.title.value.trim(), body = el.body.value.trim();
      function need(c, n, m) { setErr(form, n, c ? "" : m); if (!c) ok = false; }
      need(title.length >= 6 && title.length <= 110, "title", "Başlık 6 ile 110 karakter arasında olmalı.");
      need(body.length >= 20, "body", "Metin en az 20 karakter olmalı.");
      if (!ok) { focusFirstErr(form); return; }
      var first = body.split(/\n/)[0];
      var p = { id: "p" + Date.now().toString(36), type: el.type.value, title: title,
        summary: first.length > 140 ? first.slice(0, 137) + "…" : first, body: body, date: today(), featured: el.featured.checked };
      var list = posts(); list.push(p);
      if (!write(KEY_POSTS, list)) { setErr(form, "body", "Kaydedilemedi."); return; }
      form.reset(); drawManage();
      $("[data-saved]").innerHTML = 'Yayınlandı. <a class="more" href="' + link(p) + '">Görüntüle</a>';
    });
  };

  pages.uye = function () {
    var form = $("[data-member-form]");
    clearOnEdit(form); side(0);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var name = el.name.value.trim().replace(/\s+/g, " "), mail = el.email.value.trim().toLocaleLowerCase("tr-TR"),
          field = el.interest.value, pw = el.password.value;
      var mailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail);
      function need(c, n, m) { setErr(form, n, c ? "" : m); if (!c) ok = false; }
      need(name.split(" ").length >= 2, "name", "Adını ve soyadını yaz.");
      need(mailOk, "email", "Geçerli bir e-posta yaz.");
      if (mailOk && members().some(function (m) { return m.email === mail; })) { setErr(form, "email", "Bu e-posta zaten kayıtlı."); ok = false; }
      need(!!field, "interest", "Birini seç.");
      need(pw.length >= 8 && /\d/.test(pw) && /[^\d]/.test(pw), "password", "En az 8 karakter, harf ve rakam.");
      need(el.consent.checked, "consent", "Onay gerekli.");
      if (!ok) { focusFirstErr(form); return; }
      form.querySelector("[type=submit]").disabled = true;
      digest(mail + ":" + pw).then(function (h) {
        var list = members();
        list.push({ name: name, email: mail, interest: field, pass: h, joined: today() });
        write(KEY_MEMBERS, list);
        form.outerHTML = '<div class="done"><h2 class="wide">Hoş geldin, ' + esc(name.split(" ")[0]) + "</h2>" +
          '<p>Kaydın tamamlandı.</p><a class="cut" href="haberler.html">Haberlere geç ' + ARROW + "</a></div>";
      });
    });
  };

  function digest(s) {
    if (window.crypto && crypto.subtle && window.TextEncoder) {
      return crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)).then(function (b) {
        return Array.prototype.map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
      });
    }
    return Promise.resolve("h" + hash(s).toString(16));
  }

  chrome();
  var page = document.body.getAttribute("data-page");
  if (pages[page]) pages[page]();
  document.querySelectorAll("[data-arrow]").forEach(function (n) { n.insertAdjacentHTML("beforeend", " " + ARROW); });
})();
