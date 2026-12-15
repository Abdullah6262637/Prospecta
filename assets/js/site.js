/* Otonom Sistemleri: ortak betik
   Sunucu yok: haberler, duyurular ve üyeler tarayıcının localStorage alanında tutulur. */
(function () {
  "use strict";

  var KEY_POSTS = "os.posts.v1";
  var KEY_MEMBERS = "os.members.v1";
  var MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
  var MON3 = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"];

  var ARROW = '<svg viewBox="0 0 22 12" aria-hidden="true"><path d="M0 5h18.2L14 .8 15.2 0 21.6 6 15.2 12 14 11.2 18.2 7H0z" fill="currentColor"/></svg>';

  /* ---------- Başlangıç içerikleri ---------- */
  var SEED = [
    { id: "s1", type: "haber", featured: true, category: "Saha testi", date: "2026-12-11",
      title: "Kar altında 40 kilometre: rotayı kendisi çizdi",
      summary: "Teslimat aracımız Erzurum'daki kış testini insan müdahalesi olmadan tamamladı.",
      body: "Araç, kapanan iki yolu sensör verisiyle fark edip rotayı yeniden hesapladı.\n\nTest boyunca güvenlik sürücüsü hiç direksiyona dokunmadı. Ham sürüş kayıtlarını ocak ayında açık veri olarak yayımlayacağız." },
    { id: "s2", type: "haber", featured: true, category: "Araştırma", date: "2026-12-04",
      title: "Lidar yerine iki kamera: ilk sonuçlar",
      summary: "Düşük maliyetli stereo kamera düzeniyle engel algılamada lidar seviyesine yaklaştık.",
      body: "Kapalı alan denemelerinde 30 metreye kadar ölçülen hata payı yüzde 3'ün altında kaldı.\n\nSıradaki adım, aynı düzeni yağmurda ve gece sürüşünde denemek." },
    { id: "s3", type: "haber", featured: true, category: "İHA", date: "2026-11-27",
      title: "Sürü halinde uçan beş İHA tek komutla iniş yaptı",
      summary: "Merkezi kontrolcü olmadan, birbirleriyle konuşarak sıralı iniş.",
      body: "Her İHA yalnızca en yakın iki komşusunun konumunu biliyor. İniş sırası bu yerel bilgiden kendiliğinden ortaya çıkıyor." },
    { id: "s4", type: "haber", featured: false, category: "Topluluk", date: "2026-11-20",
      title: "Üye sayımız 1.200'ü geçti",
      summary: "Yeni üyelerin yarısından fazlası üniversite takımlarından geliyor.",
      body: "Gelen başvurular en çok otonom araçlar ve robotik alanında yoğunlaşıyor." },
    { id: "s8", type: "haber", featured: false, category: "Açık kaynak", date: "2026-11-12",
      title: "Rota planlayıcımızın kodu artık herkese açık",
      summary: "Saha testlerinde kullandığımız planlayıcı MIT lisansıyla yayında.",
      body: "Depoda simülasyon senaryoları ve örnek haritalar da var. Katkılar her hafta gözden geçiriliyor." },
    { id: "s9", type: "haber", featured: false, category: "Saha testi", date: "2026-11-03",
      title: "Tarla robotu ilk hasat sezonunu bitirdi",
      summary: "Konya'da 12 dönüm alanda sıra takibi yaparak çalıştı.",
      body: "Robot, toprak tipine göre hızını kendisi ayarladı. Sezon boyunca yalnızca iki kez manuel müdahale gerekti." },
    { id: "s5", type: "duyuru", featured: false, category: "Etkinlik", date: "2026-12-20",
      title: "Atölye: ROS 2 ile ilk otonom robotun",
      summary: "İstanbul, 14.00–18.00. Kontenjan 30 kişi, üyelere ücretsiz.",
      body: "Kendi dizüstü bilgisayarını getir. Kurulum yönergesi kayıt sonrası e-postayla gönderilecek." },
    { id: "s6", type: "duyuru", featured: false, category: "Başvuru", date: "2026-12-31",
      title: "2027 saha takımı başvuruları açıldı",
      summary: "Son başvuru günü 31 Aralık. Mühendislik öğrencileri ve mezunlar başvurabilir.",
      body: "Seçilen ekip, mart–ekim döneminde üç büyük saha testinde görev alacak." },
    { id: "s7", type: "duyuru", featured: false, category: "Bakım", date: "2026-12-16",
      title: "Simülasyon sunucusu bu gece kapalı",
      summary: "23.00–02.00 arasında bakım yapılacak.",
      body: "Kayıtlı oturumlar korunacak. Bakımdan sonra yeni sürüm otomatik yüklenecek." }
  ];

  /* ---------- Depolama ---------- */
  function read(key, fallback) {
    try { var v = JSON.parse(localStorage.getItem(key)); return v == null ? fallback : v; }
    catch (e) { return fallback; }
  }
  function write(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); return true; } catch (e) { return false; }
  }
  function posts() {
    var p = read(KEY_POSTS, null);
    if (!Array.isArray(p)) { p = SEED.slice(); write(KEY_POSTS, p); }
    return p.slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
  }
  function savePosts(list) { return write(KEY_POSTS, list); }
  function members() { var m = read(KEY_MEMBERS, []); return Array.isArray(m) ? m : []; }

  /* ---------- Yardımcılar ---------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function parts(iso) { var d = (iso || "").split("-"); return { y: +d[0], m: +d[1] - 1, d: +d[2] }; }
  function longDate(iso) { var p = parts(iso); return p.d + " " + MONTHS[p.m] + " " + p.y; }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function typeLabel(t) { return t === "duyuru" ? "Duyuru" : "Haber"; }
  function link(p) { return "haber.html?id=" + encodeURIComponent(p.id); }
  function today() { var d = new Date(); return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate()); }

  /* Her yazı için, logodaki halka ve bıçak çizgisinden türeyen kendine özgü bir kompozisyon */
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function art(seed) {
    var h = hash(String(seed));
    var r = function (n) { h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0; return h % n; };
    var cx = 160 + r(300), cy = 120 + r(140), R = 150 + r(120), w = 34 + r(30);
    var rot = r(360), gap = 50 + r(40);
    var a0 = (rot + gap) * Math.PI / 180, a1 = (rot + 360 - gap) * Math.PI / 180;
    function pt(rad, ang) { return (cx + rad * Math.cos(ang)).toFixed(1) + " " + (cy + rad * Math.sin(ang)).toFixed(1); }
    var ro = R, ri = R - w;
    var ring = "M" + pt(ro, a0) + " A" + ro + " " + ro + " 0 1 1 " + pt(ro, a1) +
               " L" + pt(ri, a1) + " A" + ri + " " + ri + " 0 1 0 " + pt(ri, a0) + "Z";
    var y0 = 300 + r(120), y1 = r(60), bend = 40 + r(60);
    var blade = "M-20 " + y0 + " Q 300 " + (y0 - 120 - bend) + " 640 " + y1 +
                " Q 300 " + (y0 - 100 - bend) + " -20 " + (y0 + 14) + "Z";
    var lines = "";
    var step = 40 + r(3) * 20;
    for (var x = step; x < 600; x += step) lines += '<path d="M' + x + ' 0V400" stroke="#CDCECF" stroke-width="1"/>';
    return '<svg viewBox="0 0 600 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' +
      lines +
      '<path d="' + ring + '" fill="#06101A"/>' +
      '<path d="' + blade + '" fill="#F4F4F2" stroke="#F4F4F2" stroke-width="14" stroke-linejoin="round"/>' +
      '<path d="' + blade + '" fill="#63676C"/>' +
      "</svg>";
  }

  /* ---------- Ortak üst bant ve alt bilgi ---------- */
  var NAV = [
    { href: "index.html#one-cikanlar", label: "Öne çıkanlar", no: "01", page: "" },
    { href: "haberler.html", label: "Haberler ve duyurular", no: "02", page: "haberler" },
    { href: "yayin-ekle.html", label: "Yayın ekle", no: "03", page: "ekle" }
  ];

  function chrome() {
    var page = document.body.getAttribute("data-page");
    var head = $("[data-masthead]");
    if (head) {
      head.className = "masthead";
      head.innerHTML =
        '<a class="masthead__brand" href="index.html" aria-label="Otonom Sistemleri ana sayfa"><img src="assets/img/logo.svg" alt="Otonom Sistemleri" width="420" height="190"></a>' +
        '<button class="masthead__toggle" type="button" aria-expanded="false" aria-controls="nav">Menü</button>' +
        '<nav class="masthead__nav" id="nav" aria-label="Ana menü">' +
        NAV.map(function (n) {
          var cur = n.page && n.page === page ? ' aria-current="page"' : "";
          return '<a href="' + n.href + '"' + cur + "><span>" + n.no + "</span>" + n.label + "</a>";
        }).join("") +
        "</nav>" +
        '<div class="masthead__cta"><a href="uye-ol.html"' + (page === "uye" ? ' aria-current="page"' : "") + ">Üye ol</a></div>";
      var t = $(".masthead__toggle", head);
      t.addEventListener("click", function () {
        var open = head.classList.toggle("is-open");
        t.setAttribute("aria-expanded", open ? "true" : "false");
        t.textContent = open ? "Kapat" : "Menü";
      });
    }
    var foot = $("[data-footer]");
    if (foot) {
      foot.className = "footer";
      foot.innerHTML =
        '<div><img src="assets/img/logo-acik.svg" alt="Otonom Sistemleri" width="420" height="190"><small>Kendi kararını veren makineler üzerine çalışan mühendislik topluluğu.</small></div>' +
        '<div><h2>Sayfalar</h2><ul>' +
        '<li><a href="index.html">Ana sayfa</a></li><li><a href="haberler.html">Haberler ve duyurular</a></li>' +
        '<li><a href="yayin-ekle.html">Yayın ekle</a></li><li><a href="uye-ol.html">Üye ol</a></li></ul></div>' +
        '<div><h2>İletişim</h2><ul><li><a href="mailto:iletisim@otonomsistemleri.org">iletisim@otonomsistemleri.org</a></li><li>İstanbul</li></ul>' +
        "<small>© " + new Date().getFullYear() + " Otonom Sistemleri</small></div>";
    }
  }

  /* ---------- Parça şablonları ---------- */
  function indexRow(p, i) {
    return '<a class="index__row" href="' + link(p) + '">' +
      '<span class="index__no" aria-hidden="true">' + pad2(i) + "</span>" +
      "<div><h3>" + esc(p.title) + "</h3><p>" + esc(p.summary) + "</p></div>" +
      '<span class="tag">' + esc(p.category) + "</span>" +
      '<span class="tag">' + longDate(p.date) + "</span></a>";
  }
  function boardRow(p) {
    var d = parts(p.date);
    return '<a class="board__row" href="' + link(p) + '">' +
      '<div class="board__date"><strong class="wide">' + pad2(d.d) + "</strong><span>" + MON3[d.m] + " " + d.y + "</span></div>" +
      '<div class="board__text"><span class="tag">' + esc(p.category) + "</span><h3>" + esc(p.title) + "</h3><p>" + esc(p.summary) + "</p></div>" +
      '<div class="board__go">' + ARROW + "</div></a>";
  }

  /* ---------- Sayfalar ---------- */
  var pages = {};

  pages.home = function () {
    var all = posts();
    var news = all.filter(function (p) { return p.type === "haber"; });
    var ann = all.filter(function (p) { return p.type === "duyuru"; });
    var feat = all.filter(function (p) { return p.featured; });

    $("[data-count=members]").textContent = (1200 + members().length).toLocaleString("tr-TR");
    $("[data-count=news]").textContent = news.length;
    $("[data-count=ann]").textContent = ann.length;

    var f = $("[data-featured]");
    if (!feat.length) {
      f.innerHTML = '<p class="empty">Henüz öne çıkarılmış yayın yok. <a href="yayin-ekle.html">Bir yayın ekleyip öne çıkarabilirsin.</a></p>';
    } else {
      var lead = feat[0];
      f.innerHTML =
        '<a class="feature" href="' + link(lead) + '">' +
        '<div class="feature__art">' + art(lead.id) + "</div>" +
        '<div class="feature__text"><div class="feature__meta"><span class="tag">' + typeLabel(lead.type) + '</span><span class="tag">' + esc(lead.category) + "</span></div>" +
        '<h3 class="feature__title wide">' + esc(lead.title) + "</h3>" +
        '<div><p class="lede">' + esc(lead.summary) + '</p><p class="tag" style="margin-top:18px">' + longDate(lead.date) + "</p></div></div></a>" +
        '<div class="index">' + feat.slice(1, 5).map(function (p, i) { return indexRow(p, i + 2); }).join("") + "</div>";
    }

    var b = $("[data-board]");
    b.innerHTML = ann.length ? ann.slice(0, 4).map(boardRow).join("") : '<p class="empty">Şu an duyuru yok.</p>';

    var shown = feat.slice(0, 5);
    var latest = news.filter(function (p) { return shown.indexOf(p) === -1; });
    if (latest.length < 3) latest = latest.concat(news.filter(function (p) { return latest.indexOf(p) === -1 && p !== feat[0]; }));
    latest = latest.slice(0, 3);
    $("[data-latest]").innerHTML = latest.map(function (p) {
      return '<a href="' + link(p) + '"><span class="tag">' + esc(p.category) + "</span><h3>" + esc(p.title) + "</h3><p>" + esc(p.summary) + '</p><span class="tag">' + longDate(p.date) + "</span></a>";
    }).join("");
  };

  pages.haberler = function () {
    var all = posts();
    var state = { type: new URLSearchParams(location.search).get("tur") || "hepsi", q: "" };
    var tabs = document.querySelectorAll("[data-filter]");
    var counts = { hepsi: all.length, haber: 0, duyuru: 0 };
    all.forEach(function (p) { counts[p.type]++; });
    tabs.forEach(function (t) { $("sup", t).textContent = counts[t.getAttribute("data-filter")]; });

    function norm(s) { return String(s).toLocaleLowerCase("tr-TR"); }
    function draw() {
      tabs.forEach(function (t) { t.setAttribute("aria-pressed", t.getAttribute("data-filter") === state.type ? "true" : "false"); });
      var q = norm(state.q.trim());
      var list = all.filter(function (p) {
        return (state.type === "hepsi" || p.type === state.type) &&
          (!q || norm(p.title + " " + p.summary + " " + p.category).indexOf(q) !== -1);
      });
      $("[data-list]").innerHTML = list.length
        ? '<div class="index">' + list.map(function (p, i) { return indexRow(p, i + 1); }).join("") + "</div>"
        : '<p class="empty">Aramanla eşleşen yayın bulunamadı.</p>';
      $("[data-result]").textContent = list.length + " yayın listeleniyor";
    }
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { state.type = t.getAttribute("data-filter"); draw(); });
    });
    $("[data-search]").addEventListener("input", function (e) { state.q = e.target.value; draw(); });
    draw();
  };

  pages.haber = function () {
    var id = new URLSearchParams(location.search).get("id");
    var p = posts().filter(function (x) { return x.id === id; })[0];
    var root = $("[data-article]");
    if (!p) {
      document.title = "Yayın bulunamadı | Otonom Sistemleri";
      root.innerHTML = '<div class="pagehead"><div class="pagehead__title"><span class="tag">Hata</span><h1 class="wide">Bu yayın bulunamadı.</h1></div><div class="pagehead__aside"><a class="arrowlink" href="haberler.html">Tüm yayınlara dön ' + ARROW + "</a></div></div>";
      return;
    }
    document.title = p.title + " | Otonom Sistemleri";
    var prose = String(p.body || "").split(/\n\s*\n/).map(function (para) { return "<p>" + esc(para).replace(/\n/g, "<br>") + "</p>"; }).join("");
    root.innerHTML =
      '<div class="article__art">' + art(p.id) + "</div>" +
      '<article class="article"><aside class="article__meta"><dl>' +
      "<div><dt>Tür</dt><dd>" + typeLabel(p.type) + "</dd></div>" +
      "<div><dt>Kategori</dt><dd>" + esc(p.category) + "</dd></div>" +
      "<div><dt>Tarih</dt><dd>" + longDate(p.date) + "</dd></div></dl>" +
      '<a class="arrowlink" href="haberler.html?tur=' + p.type + '">' + (p.type === "duyuru" ? "Tüm duyurular" : "Tüm haberler") + " " + ARROW + "</a></aside>" +
      '<div class="article__body"><h1 class="wide">' + esc(p.title) + '</h1><p class="lede">' + esc(p.summary) + '</p><div class="prose">' + prose + "</div></div></article>";
  };

  /* Form yardımcıları */
  function setErr(form, name, msg) {
    var el = form.querySelector('[data-err="' + name + '"]');
    if (el) el.textContent = msg || "";
    var field = el && el.closest(".field");
    if (field) field.classList.toggle("is-bad", !!msg);
    var input = form.elements[name];
    if (input && input.setAttribute && !input.length) input.setAttribute("aria-invalid", msg ? "true" : "false");
  }
  function firstBad(form) { var f = form.querySelector(".field.is-bad input, .field.is-bad textarea, .field.is-bad select"); if (f) f.focus(); }

  pages.ekle = function () {
    var form = $("[data-post-form]");
    form.elements.date.value = today();

    function drawManage() {
      var mine = posts();
      $("[data-manage]").innerHTML = mine.map(function (p) {
        return '<div class="manage__row"><span class="tag">' + typeLabel(p.type) + "</span>" +
          '<h3><a href="' + link(p) + '">' + esc(p.title) + "</a></h3>" +
          '<button class="textbtn" type="button" data-feat="' + esc(p.id) + '">' + (p.featured ? "Öne çıkarmayı kaldır" : "Öne çıkar") + "</button>" +
          '<button class="textbtn" type="button" data-del="' + esc(p.id) + '">Sil</button></div>';
      }).join("") || '<p class="empty">Yayın yok.</p>';
    }
    $("[data-manage]").addEventListener("click", function (e) {
      var del = e.target.getAttribute("data-del"), ft = e.target.getAttribute("data-feat");
      if (!del && !ft) return;
      var list = posts();
      if (del) {
        var item = list.filter(function (p) { return p.id === del; })[0];
        if (!item || !confirm("“" + item.title + "” silinsin mi?")) return;
        list = list.filter(function (p) { return p.id !== del; });
      } else {
        list.forEach(function (p) { if (p.id === ft) p.featured = !p.featured; });
      }
      savePosts(list); drawManage();
    });
    drawManage();

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var type = el.type.value, title = el.title.value.trim(), cat = el.category.value.trim(),
          sum = el.summary.value.trim(), body = el.body.value.trim(), date = el.date.value;
      function need(cond, name, msg) { setErr(form, name, cond ? "" : msg); if (!cond) ok = false; }
      need(!!type, "type", "Yayın türünü seç.");
      need(title.length >= 6 && title.length <= 110, "title", "Başlık 6 ile 110 karakter arasında olmalı.");
      need(!!cat, "category", "Bir kategori yaz.");
      need(sum.length >= 10 && sum.length <= 200, "summary", "Özet 10 ile 200 karakter arasında olmalı.");
      need(body.length >= 20, "body", "Metin en az 20 karakter olmalı.");
      need(/^\d{4}-\d{2}-\d{2}$/.test(date), "date", "Geçerli bir tarih seç.");
      if (!ok) { firstBad(form); return; }
      var p = { id: "p" + Date.now().toString(36), type: type, title: title, category: cat, summary: sum, body: body, date: date, featured: el.featured.checked };
      var list = posts(); list.push(p);
      if (!savePosts(list)) { setErr(form, "body", "Kaydedilemedi: tarayıcı depolaması dolu ya da kapalı."); return; }
      form.reset(); form.elements.date.value = today();
      $("[data-saved]").innerHTML = '<div class="receipt"><div><span class="tag">Yayınlandı</span><strong class="wide">' + typeLabel(p.type) + '</strong></div><div>' + esc(p.title) + '</div><div><a class="arrowlink" href="' + link(p) + '">Yayını görüntüle ' + ARROW + "</a></div></div>";
      drawManage();
      $("[data-saved]").scrollIntoView({ block: "start" });
    });
    form.addEventListener("input", function (e) { if (e.target.name) setErr(form, e.target.name, ""); });
    form.addEventListener("change", function (e) { if (e.target.name) setErr(form, e.target.name, ""); });
  };

  pages.uye = function () {
    var form = $("[data-member-form]");
    form.addEventListener("input", function (e) { if (e.target.name) setErr(form, e.target.name, ""); });
    form.addEventListener("change", function (e) { if (e.target.name) setErr(form, e.target.name, ""); });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var name = el.name.value.trim().replace(/\s+/g, " "), mail = el.email.value.trim().toLocaleLowerCase("tr-TR"),
          phone = el.phone.value.trim(), field = el.interest.value, pw = el.password.value, pw2 = el.password2.value;
      function need(cond, n, msg) { setErr(form, n, cond ? "" : msg); if (!cond) ok = false; }
      need(name.split(" ").length >= 2 && name.length >= 5, "name", "Adını ve soyadını yaz.");
      need(/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail), "email", "Geçerli bir e-posta adresi yaz.");
      if (/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail)) {
        if (members().some(function (m) { return m.email === mail; })) { setErr(form, "email", "Bu e-posta ile zaten üye olunmuş."); ok = false; }
      }
      need(!phone || /^[0-9 ()+-]{10,18}$/.test(phone), "phone", "Telefonu rakamlarla yaz, örneğin 0532 000 00 00.");
      need(!!field, "interest", "Bir ilgi alanı seç.");
      need(pw.length >= 8 && /\d/.test(pw) && /[a-zA-ZçğıöşüÇĞİÖŞÜ]/.test(pw), "password", "Şifre en az 8 karakter olmalı, harf ve rakam içermeli.");
      need(pw2 === pw && pw2.length > 0, "password2", "Şifreler aynı değil.");
      need(el.consent.checked, "consent", "Devam etmek için onay vermelisin.");
      if (!ok) { firstBad(form); return; }

      var btn = form.querySelector("[type=submit]"); btn.disabled = true;
      digest(mail + ":" + pw).then(function (h) {
        var list = members();
        var no = 1201 + list.length;
        list.push({ no: no, name: name, email: mail, phone: phone, interest: field, pass: h, joined: today() });
        write(KEY_MEMBERS, list);
        $("[data-sheet]").innerHTML =
          '<div class="sheet__aside" style="grid-column:1/-1;padding-top:56px;padding-bottom:72px;max-width:720px">' +
          '<span class="tag">Kayıt tamamlandı</span>' +
          '<h2 class="wide" style="font-size:clamp(34px,4.4vw,64px)">Hoş geldin, ' + esc(name.split(" ")[0]) + "</h2>" +
          '<div class="receipt"><div><span class="tag">Üye numaran</span><strong class="wide">' + String(no).padStart(5, "0") + "</strong></div>" +
          "<div><span class=\"tag\">İlgi alanı</span><p>" + esc(field) + "</p></div>" +
          "<div><span class=\"tag\">E-posta</span><p>" + esc(mail) + "</p></div></div>" +
          '<a class="cut" href="haberler.html">Haberlere göz at ' + ARROW + "</a></div>";
        window.scrollTo(0, 0);
      });
    });
  };

  function digest(s) {
    if (window.crypto && crypto.subtle && window.TextEncoder) {
      return crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)).then(function (buf) {
        return Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
      });
    }
    return Promise.resolve("h" + hash(s).toString(16));
  }

  /* ---------- Başlat ---------- */
  chrome();
  var page = document.body.getAttribute("data-page");
  if (pages[page]) pages[page]();
  document.querySelectorAll("[data-arrow]").forEach(function (n) { n.insertAdjacentHTML("beforeend", " " + ARROW); });
})();
