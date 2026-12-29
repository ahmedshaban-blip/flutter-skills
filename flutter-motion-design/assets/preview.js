/* The preview engine. One file, no imports, no network: it reads the spec the
   builder wrote into the page and drives everything from it.

   The page always starts with full motion. It deliberately does NOT read
   prefers-reduced-motion: this is a preview of motion, and a reviewer whose OS
   has animation off still has to be able to see what he is choosing. The
   Reduced motion control is a manual, preview-only toggle, and the skill's
   implementation guidance still gates every animation on the platform setting. */
(function () {
  "use strict";
  var spec = JSON.parse(document.getElementById("spec").textContent);
  var MODES = ["calm", "medium", "bold"];

  // -- solvers ------------------------------------------------------------
  /* ---- Flutter's Cubic(x1, y1, x2, y2): bisect x, read y ---- */
  function bezier(a, b, u) {
    var m = 1 - u;
    return 3 * a * m * m * u + 3 * b * m * u * u + u * u * u;
  }
  function cubic(points) {
    var p1x = points[0], p1y = points[1], p2x = points[2], p2y = points[3];
    return function (t) {
      if (t <= 0) return 0;
      if (t >= 1) return 1;
      var lo = 0, hi = 1, u = t;
      for (var i = 0; i < 40; i++) {
        var est = bezier(p1x, p2x, u);
        if (Math.abs(est - t) < 1e-6) break;
        if (est < t) { lo = u; } else { hi = u; }
        u = (lo + hi) / 2;
      }
      return bezier(p1y, p2y, u);
    };
  }

  /* ---- Flutter's SpringSimulation, same three parameters ---- */
  function spring(s) {
    var m = s.mass, k = s.stiffness, c = s.damping;
    var cmk = c * c - 4 * m * k;
    var distance = -1, velocity = 0;
    if (Math.abs(cmk) < 1e-9) {
      var r0 = -c / (2 * m), c1 = distance, c2 = velocity - r0 * distance;
      return function (t) { return 1 + (c1 + c2 * t) * Math.exp(r0 * t); };
    }
    if (cmk > 0) {
      var q = Math.sqrt(cmk);
      var r1 = (-c - q) / (2 * m), r2 = (-c + q) / (2 * m);
      var k2 = (velocity - r1 * distance) / (r2 - r1), k1 = distance - k2;
      return function (t) { return 1 + k1 * Math.exp(r1 * t) + k2 * Math.exp(r2 * t); };
    }
    var w = Math.sqrt(4 * m * k - c * c) / (2 * m);
    var rr = c / (2 * m);
    var a1 = distance, a2 = (velocity + rr * distance) / w;
    return function (t) {
      return 1 + Math.exp(-rr * t) * (a1 * Math.cos(w * t) + a2 * Math.sin(w * t));
    };
  }

  function curveFor(curve) {
    if (!curve) return function (t) { return t; };
    if (curve.kind === "spring") return spring(curve);
    return cubic(curve.points);
  }

  // -- end solvers --
  var clamp = function (v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); };
  var pick = function (a, b) { return (a && Object.keys(a).length) ? a : b; };
  var $ = function (sel, root) { return root.querySelector(sel); };
  var $$ = function (sel, root) {
    return Array.prototype.slice.call(root.querySelectorAll(sel));
  };

  /* ---------------------------------------------------------------- a card */
  function Card(root, proposal) {
    this.root = root;
    this.p = proposal;
    this.mode = proposal.mode;
    this.speed = 1;
    this.reduced = false;
    this.chosen = false;
    this.raf = null;
    this.t0 = null;
    this.geom = proposal.motion;
    this.exit = proposal.exit;
    this.targets = [];
    for (var i = 0; i < proposal.targets.length; i++) {
      var el = $("[data-mid='" + proposal.targets[i] + "']", root);
      if (el) this.targets.push(el);
    }
    this.bind();
    this.setMode(proposal.mode, true);
  }

  Card.prototype.payload = function () { return this.p.modes[this.mode] || null; };

  // What this card animates right now: the geometry of the mode it is in, not
  // the geometry of the mode the spec was written in.
  Card.prototype.motion = function () { return this.geom || this.p.motion; };

  Card.prototype.line = function () {
    var payload = this.payload() || {};
    if (payload.unavailable || !payload.duration) {
      return this.p.row + " | " + this.mode + " | not used in this mode - " + this.p.name;
    }
    return this.p.row + " | " + this.mode + " | " + payload.duration + " ms | " +
           payload.curveLabel + " - " + this.p.name;
  };

  Card.prototype.bind = function () {
    var self = this;
    $$("[data-mode]", this.root).forEach(function (b) {
      b.addEventListener("click", function () { self.setMode(b.getAttribute("data-mode")); });
    });
    var replay = $("[data-act='replay']", this.root);
    if (replay) replay.addEventListener("click", function () { self.play(); });
    $$("[data-speed]", this.root).forEach(function (b) {
      b.addEventListener("click", function () {
        self.speed = parseFloat(b.getAttribute("data-speed"));
        $$("[data-speed]", self.root).forEach(function (o) {
          o.setAttribute("aria-pressed", o === b ? "true" : "false");
        });
        self.play();
      });
    });
    var red = $("[data-act='reduced']", this.root);
    if (red) red.addEventListener("click", function () { self.setReduced(!self.reduced); });
    var check = $("[data-card-check]", this.root);
    if (check) check.addEventListener("change", function () { self.setChosen(check.checked); });
  };

  Card.prototype.setChosen = function (on) {
    this.chosen = on;
    this.root.classList.toggle("chosen", on);
    var check = $("[data-card-check]", this.root);
    if (check && check.checked !== on) check.checked = on;
    App.refreshSummary();
  };

  Card.prototype.setMode = function (mode, silent) {
    var payload = this.p.modes[mode];
    if (!payload) return false;
    var note = $("[data-mode-note]", this.root);
    if (payload.unavailable) {
      if (note) note.textContent = "Not used in " + mode + " mode: " + payload.unavailable;
      this.root.classList.add("mode-off");
      return false;
    }
    this.root.classList.remove("mode-off");
    if (note) note.textContent = "";
    this.mode = mode;
    this.root.setAttribute("data-mode", mode);
    $$("[data-mode]", this.root).forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-mode") === mode ? "true" : "false");
    });
    var nums = $("[data-nums]", this.root);
    if (nums) {
      nums.innerHTML = payload.numbers.map(function (row) {
        return "<dt>" + row[0] + "</dt><dd>" + row[1] + "</dd>";
      }).join("");
    }
    var dart = $("[data-dart]", this.root);
    if (dart) dart.textContent = payload.dart;
    this.curve = curveFor(payload.curve);
    this.duration = payload.duration;
    this.geom = payload.motion || this.p.motion;
    this.exit = payload.exit === undefined ? this.p.exit : payload.exit;
    if (!silent) this.play();
    App.refreshSummary();
    return true;
  };

  Card.prototype.setReduced = function (on) {
    this.reduced = on;
    this.root.classList.toggle("reduced", on);
    var red = $("[data-act='reduced']", this.root);
    if (red) red.setAttribute("aria-pressed", on ? "true" : "false");
    this.play();
  };

  Card.prototype.apply = function (el, state) {
    var y = state.y || 0, x = state.x || 0;
    var s = (state.scale === undefined ? 1 : state.scale);
    var o = (state.opacity === undefined ? 1 : state.opacity);
    el.style.transform = "translate3d(" + x + "px," + y + "px,0) scale(" + s + ")";
    el.style.opacity = o;
  };

  Card.prototype.mix = function (from, to, p) {
    var out = {}, keys = ["y", "x", "scale", "opacity"];
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i], dflt = (k === "scale" || k === "opacity") ? 1 : 0;
      var a = from[k] === undefined ? dflt : from[k];
      var b = to[k] === undefined ? dflt : to[k];
      out[k] = a + (b - a) * p;
    }
    return out;
  };

  Card.prototype.timeline = function () {
    var m = this.motion();
    var spread = Math.min(this.targets.length - 1, (m.staggerMax || 1) - 1) * (m.stagger || 0);
    if (spread < 0) spread = 0;
    var phases = [{ name: "enter", dur: this.duration + spread, stagger: m.stagger || 0 }];
    phases.push({ name: "hold", dur: m.holdMs });
    if (this.exit) {
      phases.push({ name: "exit", dur: this.exit.duration });
      phases.push({ name: "hold", dur: m.holdMs });
    }
    return phases;
  };

  Card.prototype.play = function () {
    if (this.raf) cancelAnimationFrame(this.raf);
    this.raf = null;
    if (this.reduced) { this.playReduced(); return; }
    if (!this.duration) { this.settle(); return; }
    var self = this;
    this.phases = this.timeline();
    this.total = 0;
    for (var i = 0; i < this.phases.length; i++) this.total += this.phases[i].dur;
    if (this.total <= 0) this.total = 1;
    this.t0 = null;
    var step = function (now) {
      if (self.t0 === null) self.t0 = now;
      self.render(((now - self.t0) * self.speed) % self.total);
      self.raf = requestAnimationFrame(step);
    };
    this.raf = requestAnimationFrame(step);
  };

  Card.prototype.playReduced = function () {
    var r = this.p.reduced || {};
    var dur = r.duration || 0;
    var to = this.motion().to || {};
    if (!dur) { this.settle(); return; }
    var self = this, t0 = null;
    var step = function (now) {
      if (t0 === null) t0 = now;
      var p = clamp((now - t0) / (dur / self.speed), 0, 1);
      var endOpacity = (to.opacity === undefined ? 1 : to.opacity);
      var endScale = (to.scale === undefined ? 1 : to.scale);
      for (var i = 0; i < self.targets.length; i++) {
        self.apply(self.targets[i], { opacity: endOpacity * p, y: 0, x: 0, scale: endScale });
      }
      if (p < 1) { self.raf = requestAnimationFrame(step); } else { self.raf = null; }
    };
    this.raf = requestAnimationFrame(step);
  };

  Card.prototype.settle = function () {
    var to = this.motion().to || {};
    for (var i = 0; i < this.targets.length; i++) this.apply(this.targets[i], to);
  };

  Card.prototype.render = function (t) {
    var m = this.motion();
    var at = 0, phase = this.phases[0];
    for (var i = 0; i < this.phases.length; i++) {
      if (t < at + this.phases[i].dur || i === this.phases.length - 1) { phase = this.phases[i]; break; }
      at += this.phases[i].dur;
    }
    var local = t - at;
    var from = m.from || {}, to = m.to || {};
    for (var j = 0; j < this.targets.length; j++) {
      var el = this.targets[j];
      if (phase.name === "enter") {
        var delay = Math.min(j, (m.staggerMax || 1) - 1) * phase.stagger;
        var p = clamp((local - delay) / this.duration, 0, 1);
        this.apply(el, this.mix(from, to, this.curve(p)));
      } else if (phase.name === "exit") {
        var ex = this.exit;
        var q = clamp(local / ex.duration, 0, 1);
        this.apply(el, this.mix(pick(ex.from, to), pick(ex.to, from), curveFor(ex.curve)(q)));
      } else {
        this.apply(el, to);
      }
    }
  };

  /* ---------------------------------------------------------------- the page */
  var App = {
    cards: [],
    groups: [],

    start: function () {
      var self = this;
      var byId = {};
      spec.proposals.forEach(function (p) { byId[p.id] = p; });
      this.cards = $$(".card", document).map(function (root) {
        return new Card(root, byId[root.getAttribute("data-proposal")]);
      });
      this.groups = $$(".group", document).map(function (root) {
        var ids = $$(".card", root).map(function (c) { return c.getAttribute("data-proposal"); });
        return { root: root, ids: ids, name: root.getAttribute("data-group") };
      });
      this.groups.forEach(function (g) {
        var box = $("[data-group-check]", g.root);
        if (box) {
          box.addEventListener("change", function () {
            var on = box.checked;
            self.cards.forEach(function (c) {
              if (g.ids.indexOf(c.p.id) >= 0) c.setChosen(on);
            });
          });
        }
      });
      var all = document.getElementById("replay-all");
      if (all) all.addEventListener("click", function () {
        self.cards.forEach(function (c) { c.play(); });
      });
      $$("[data-global-mode]", document).forEach(function (b) {
        b.addEventListener("click", function () {
          var mode = b.getAttribute("data-global-mode");
          $$("[data-global-mode]", document).forEach(function (o) {
            o.setAttribute("aria-pressed", o === b ? "true" : "false");
          });
          self.cards.forEach(function (c) { c.setMode(mode); });
        });
      });
      var redAll = document.getElementById("reduced-all");
      if (redAll) redAll.addEventListener("click", function () {
        var on = redAll.getAttribute("aria-pressed") !== "true";
        redAll.setAttribute("aria-pressed", on ? "true" : "false");
        self.cards.forEach(function (c) { c.setReduced(on); });
      });
      var copy = document.getElementById("copy");
      if (copy) copy.addEventListener("click", function () { self.copy(); });
      var sel = document.getElementById("select-text");
      if (sel) sel.addEventListener("click", function () { self.showText(); });
      this.refreshSummary();
      this.cards.forEach(function (c, i) {
        window.setTimeout(function () { c.play(); }, i * 90);
      });
    },

    chosenCards: function () {
      return this.cards.filter(function (c) { return c.chosen; });
    },

    summaryText: function () {
      var chosen = this.chosenCards();
      var lines = ["Chosen motions - " + spec.screen + " (default " + spec.defaultMode +
                   ", " + spec.theme + ")"];
      if (!chosen.length) {
        lines.push("Nothing chosen yet.");
        return lines.join("\n");
      }
      var byGroup = {};
      chosen.forEach(function (c) {
        (byGroup[c.p.group] = byGroup[c.p.group] || []).push(c);
      });
      Object.keys(byGroup).forEach(function (name) {
        lines.push("");
        lines.push(name);
        byGroup[name].forEach(function (c) { lines.push("  " + c.line()); });
      });
      lines.push("");
      lines.push(chosen.length + " of " + this.cards.length + " chosen");
      return lines.join("\n");
    },

    refreshSummary: function () {
      this.groups.forEach(function (g) {
        var chosen = g.ids.filter(function (id) {
          var card = App.cards.filter(function (c) { return c.p.id === id; })[0];
          return card && card.chosen;
        }).length;
        var box = $("[data-group-count]", g.root);
        if (box) box.innerHTML = "<b>" + chosen + "</b> / " + g.ids.length + " chosen";
        var check = $("[data-group-check]", g.root);
        if (check) {
          check.checked = chosen === g.ids.length && chosen > 0;
          check.indeterminate = chosen > 0 && chosen < g.ids.length;
        }
      });
      var body = document.getElementById("summary-body");
      var count = document.getElementById("summary-count");
      var chosen = this.chosenCards();
      if (count) count.innerHTML = "<b>" + chosen.length + "</b> chosen";
      if (!body) return;
      if (!chosen.length) {
        body.innerHTML = '<span class="empty">Tick a card to add it to what you are asking for.</span>';
        return;
      }
      var out = [];
      var byGroup = {};
      chosen.forEach(function (c) { (byGroup[c.p.group] = byGroup[c.p.group] || []).push(c); });
      Object.keys(byGroup).forEach(function (name) {
        out.push('<span class="grp">' + name + "</span>");
        byGroup[name].forEach(function (c) { out.push("  " + c.line()); });
      });
      body.innerHTML = out.join("\n");
    },

    showText: function () {
      var ta = document.getElementById("summary-text");
      if (!ta) return;
      ta.value = this.summaryText();
      ta.classList.add("show");
      document.querySelector(".summary").classList.add("as-text");
      ta.focus();
      ta.select();
      var note = document.getElementById("copy-note");
      if (note) note.textContent = "The text is selected: copy it yourself with Ctrl/Cmd+C.";
    },

    copy: function () {
      var self = this;
      var text = this.summaryText();
      var note = document.getElementById("copy-note");
      var done = function (ok) {
        if (ok) {
          document.querySelector(".summary").classList.remove("as-text");
          if (note) note.textContent = "Copied. Paste it back in the chat.";
        } else {
          self.showText();
        }
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); },
                                                 function () { done(false); });
      } else {
        done(false);
      }
    }
  };

  window.__preview = App;
  App.start();
})();
