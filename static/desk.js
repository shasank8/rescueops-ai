const $ = id => document.getElementById(id)
const issues = {
    CUSTOMER_NOT_REACHABLE: "Unreachable",
    FUTURE_DELIVERY_REQUESTED: "Later delivery",
    CUSTOMER_REFUSED: "Refused",
    ADDRESS_ISSUE: "Address issue",
    COD_NOT_READY: "Cash unavailable"
}
const states = {
    open: "Awaiting reply",
    confirm: "Confirming",
    writing: "Saving",
    resolved: "Resolved",
    closed: "Closed",
    human: "Human",
    opted_out: "Opted out"
}
const languages = {
    en: "English",
    ta: "Tamil",
    hi: "Hindi",
    hinglish: "Hinglish"
}
const paths = ["M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10", "M4 12l5 5L20 6", "M3 18l6-7 4 4 8-10M15 5h6v6", "M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0"]
let settings = {
    pin: true,
    spend: 0
}
let all = [],
    active, page = 0,
    historyMode = false,
    pin = "",
    timer, selectedState
const size = 7
for (const [id, dict] of Object.entries({
        lang: languages,
        status: states,
        reason: issues
    })) {
    for (const [val, label] of Object.entries(dict)) $(id).add(new Option(label, val))
    $(id).onchange = reset
}

function notify(msg) {
    $("toast").textContent = msg;
    $("toast").hidden = false
    clearTimeout(timer);
    timer = setTimeout(() => $("toast").hidden = true, 4200)
}
async function api(url, body) {
    const r = await fetch("/api/" + url, body ? {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-Ops-Pin": pin
        },
        body: JSON.stringify(body)
    } : {})
    if (!r.ok) {
        if (r.status === 403) pin = "";
        throw Error(({
            403: "Incorrect operator PIN",
            409: "Conversation has already closed",
            400: "Check your message or policy restrictions"
        })[r.status] || "Action unavailable. Check the timeline and retry.")
    }
    return r.json()
}

function element(tag, cls, text) {
    const n = document.createElement(tag);
    n.className = cls;
    n.textContent = text;
    return n
}

function stats() {
    const resolved = all.filter(r => r.state === "resolved")
    const recovered = resolved.filter(r => r.outcome !== "rto").length
    const times = resolved.map(r => (r.ended - r.created) / 60).sort((a, b) => a - b)
    const mid = Math.floor(times.length / 2)
    const median = times.length ? (times[mid] + times[Math.floor((times.length - 1) / 2)]) / 2 : 0
    $("cost").textContent = settings.spend > 0 && recovered ? "₹" + (settings.spend / recovered).toFixed(2) + " per accepted recovery · ₹" + settings.spend + " recorded spend" : "Local inference · No model API fees. Set pilot spend to estimate cost per recovery."
    updateInsights(recovered)
    const cards = [
        ["Contacted", all.length.toLocaleString(), "First message sent"],
        ["Resolved", resolved.length, all.filter(r => r.state === "human").length + " need a human"],
        ["Recovery rate", all.length ? (100 * recovered / all.length).toFixed(1) + "%" : "—", recovered + " of " + all.length + " contacted"],
        ["Median resolution", times.length ? median.toFixed(1) + " min" : "—", "From first contact"]
    ]
    $("stats").innerHTML = cards.map(([name, n, sub], i) => '<div class="stat">' + name + '<em>' + n + '</em><i>' + sub + '</i><svg viewBox="0 0 24 24" fill="none" stroke="' + (i ? "#438679" : "#bafa68") + '" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="' + paths[i] + '"/></svg></div>').join("")
}

function reset() {
    page = 0;
    render()
}

function render() {
    const q = $("search").value.trim().toLowerCase()
    const rows = all.filter(r => [r.awb, r.brand, r.city].join(" ").toLowerCase().includes(q) && ["status", "reason", "lang"].every(k => !$(k).value || $(k).value === r[k === "status" ? "state" : k]))
    document.querySelectorAll("nav button").forEach(b => b.classList.toggle("selected", b.dataset.filter === $("status").value))
    $("count").textContent = rows.length.toLocaleString()
    page = Math.max(0, Math.min(page, Math.ceil(rows.length / size) - 1))
    const first = page * size
    if (rows.length && !rows.some(r => r.id === active)) {
        active = rows[first].id;
        $("msg").value = "";
        $("role").value = "customer";
        historyMode = false;
        detail()
    }
    $("paging").textContent = rows.length ? (first + 1) + "–" + Math.min(rows.length, first + size) + " of " + rows.length : "No matching shipments"
    $("prev").disabled = !page;
    $("next").disabled = first + size >= rows.length
    $("list").replaceChildren()
    for (const r of rows.slice(first, first + size)) {
        const btn = element("button", "row" + (r.id === active ? " active" : ""), "")
        const a = element("span", "", r.brand),
            b = element("span", "", issues[r.reason] || r.reason)
        a.append(element("i", "", r.awb));
        b.append(element("i", "", r.city + " · " + languages[r.lang]))
        btn.append(a, b, element("label", r.state, states[r.state]))
        btn.onclick = () => {
            active = r.id;
            historyMode = false;
            $("msg").value = "";
            $("role").value = "customer";
            render();
            detail();
            if (innerWidth < 1051) $("detail").scrollIntoView({
                behavior: "smooth"
            })
        }
        $("list").append(btn)
    }
}
async function detail() {
    const row = all.find(r => r.id === active)
    if (!row) return
    const data = await api("chat/" + row.id)
    if (active !== row.id) return
    $("customerLink").href = "/static/customer.html#" + row.id
    selectedState = data.state
    $("current").textContent = row.brand
    $("meta").textContent = [row.awb, row.city, languages[row.lang], states[data.state]].join(" · ")
    $("take").textContent = data.state === "human" ? "Resume AI" : "Take over"
    $("take").disabled = !["open", "human", "confirm"].includes(data.state)
    $("chat").classList.toggle("on", !historyMode);
    $("timeline").classList.toggle("on", historyMode)
    const feed = $("feed")
    const bottom = feed.scrollHeight - feed.scrollTop - feed.clientHeight < 40
    feed.replaceChildren()
    for (const m of historyMode ? data.events : data.messages) {
        const block = element("div", historyMode ? "event" : "bubble " + m.who, "")
        const stamp = new Date(m.at * 1000).toLocaleTimeString("en-IN", {
            hour: "2-digit",
            minute: "2-digit",
            timeZone: "Asia/Kolkata"
        }) + " IST"
        block.append(element("time", "", (historyMode ? "" : ({
            customer: "Customer",
            agent: "RescueOps AI",
            operator: "Operator"
        })[m.who] + " · ") + stamp))
        block.append(element(historyMode ? "span" : "p", "", historyMode ? m.event : m.text));
        feed.append(block)
    }
    if (bottom || feed.dataset.id !== active) feed.scrollTop = feed.scrollHeight
    feed.dataset.id = active
    $("role").options[1].disabled = data.state !== "human"
    $("msg").disabled = $("send").disabled = !["open", "confirm", "human"].includes(data.state)
    $("msg").placeholder = $("msg").disabled ? "Conversation closed" : $("role").value === "operator" ? "Reply as operator…" : "Reply as the customer…"
}
async function refresh() {
    try {
        all = await api("inbox");
        $("live").textContent = "Live · Sandbox"
        if (!active && all.length) active = all[0].id
        stats();
        render();
        await detail()
    } catch (e) {
        $("live").textContent = "Reconnecting";
        notify(e.message)
    }
}
$("search").oninput = reset
$("prev").onclick = () => {
    page--;
    render()
}
$("next").onclick = () => {
    page++;
    render()
}
$("clear").onclick = () => {
    for (const k of ["search", "reason", "status", "lang"]) $(k).value = "";
    reset()
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => {
    $("status").value = b.dataset.filter;
    reset()
})
$("refresh").onclick = refresh
$("chat").onclick = () => {
    historyMode = false;
    detail()
}
$("timeline").onclick = () => {
    historyMode = true;
    detail()
}
$("role").onchange = detail
$("take").onclick = async () => {
    if (settings.pin) pin = pin || prompt("Operator PIN") || ""
    if (settings.pin && !pin) return
    try {
        const take = selectedState !== "human"
        await api("ops/" + active, {
            action: take ? "takeover" : "release"
        })
        $("role").value = take ? "operator" : "customer";
        await refresh()
    } catch (e) {
        notify(e.message)
    }
}
$("compose").onsubmit = async e => {
    e.preventDefault()
    const text = $("msg").value.trim(),
        op = $("role").value === "operator"
    if (!text || !active) return
    if (op && settings.pin && !pin) {
        pin = prompt("Operator PIN") || "";
        if (!pin) return
    }
    $("send").disabled = true
    try {
        await api((op ? "ops/" : "chat/") + active, {
            action: "reply",
            text
        })
        $("msg").value = "";
        historyMode = false
    } catch (e) {
        notify(e.message)
    }
    await refresh();
    $("msg").focus()
}
for (const [name, label] of Object.entries(issues)) $("newReason").add(new Option(label, name))
for (const [name, label] of Object.entries(languages)) $("newLang").add(new Option(label, name))
$("demo").onclick = () => $("create").showModal()
$("cancel").onclick = () => $("create").close()
$("start").onclick = async () => {
    $("start").disabled = true
    try {
        const result = await api("demo", {
            reason: $("newReason").value,
            lang: $("newLang").value
        })
        $("clear").click();
        active = result.id;
        historyMode = false;
        $("msg").value = "";
        $("role").value = "customer"
        $("create").close();
        await refresh()
        if (innerWidth < 1051) $("detail").scrollIntoView()
    } catch (e) {
        $("create").close();
        notify(e.message)
    }
    $("start").disabled = false
}
api("settings").then(s => {
    settings = s;
    refresh()
})
setInterval(refresh, 15000)
function bar(label, value, total, caption, onSelect) {
    const row = element(onSelect ? "button" : "div", "bar", "")
    const track = element("span","track","")
    const fill = element("span","fill","")
    fill.style.width = (total ? 100 * value / total : 0) + "%"
    track.append(fill)
    row.append(element("span","",label),element("span","",caption),track)
    if (onSelect) row.onclick = onSelect
    return row
}

function updateInsights(recovered) {
    $("breakdown").replaceChildren()
    const counts = Object.keys(issues).map(key => [key, all.filter(r => r.reason === key).length])
    for (const [key,n] of counts.sort((a,b) => b[1]-a[1])) {
        $("breakdown").append(bar(issues[key], n, all.length, n.toLocaleString(), () => {
            $("clear").click()
            $("reason").value = key
            reset()
            $("desk").scrollIntoView({behavior:"smooth"})
        }))
    }
    $("rescues").textContent = recovered + " accepted recoveries"
    $("spend").oninput = () => {
        const amount = $("spend").valueAsNumber
        $("estimate").textContent = !recovered ? "Cost per recovery is available after the first recovery." :
            Number.isFinite(amount) && amount >= 0 ? "Scenario · ₹" + (amount / recovered).toFixed(2) + " per recovery" : "Pilot target · ₹10 or less per recovery"
    }
    $("spend").oninput()
}

$("insights").onclick = () => {
    $("analysis").hidden = !$("analysis").hidden
    $("insights").setAttribute("aria-expanded", String(!$("analysis").hidden))
}
fetch("/static/replay.json").then(r => r.json()).then(rows => {
    let passed = 0, total = 0
    for (const [lang,result] of Object.entries(rows)) {
        passed += result.passed
        total += result.total
        $("replay").append(bar(languages[lang],result.passed,result.total,result.passed+" / "+result.total))
    }
    $("score").textContent = passed+" / "+total+" cases passed"
}).catch(() => $("score").textContent = "Replay results unavailable")

