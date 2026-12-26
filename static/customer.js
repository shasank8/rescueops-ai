const $ = id => document.getElementById(id)
const cid = location.hash.slice(1)
const url = "/api/chat/" + encodeURIComponent(cid)
let sending = false, sequence = 0, last = ""

async function refresh() {
    const current = ++sequence
    try {
        const response = await fetch(url, {cache:"no-store"})
        if (!response.ok) throw Error()
        const {messages,state} = await response.json()
        if (current !== sequence) return
        const writable = ["open","confirm","human"].includes(state)
        $("status").textContent = ({
            human:"With the delivery team", confirm:"Awaiting your confirmation",
            open:"Delivery assistant", writing:"Saving your choice…",
            resolved:"Request completed", opted_out:"Opted out", closed:"Chat closed"
        })[state]
        $("send").disabled = $("text").disabled = !writable || sending
        $("choices").hidden = state !== "confirm" || sending
        const signature = JSON.stringify(messages)
        if (signature === last) return
        last = signature
        const list = $("thread")
        list.replaceChildren()
        for (const m of messages) {
            const block = document.createElement("div")
            block.className = "bubble " + m.who
            const text = document.createElement("p")
            text.textContent = m.text
            const time = document.createElement("time")
            time.textContent = ({operator:"Operator",agent:"Assistant",customer:"You"})[m.who] +
                " · " + new Date(m.at*1000).toLocaleTimeString("en-IN",{hour:"2-digit",minute:"2-digit",timeZone:"Asia/Kolkata"})+" IST"
            block.append(text,time)
            list.append(block)
        }
        list.scrollTop = list.scrollHeight
    } catch {
        $("status").textContent = "Chat unavailable · retrying"
    }
}

async function send(text) {
    if (!text || sending) return
    sending = true
    $("send").disabled = true
    $("choices").hidden = true
    try {
        const result = await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})})
        if (!result.ok) throw Error()
        $("text").value = ""
    } catch {
        alert("Could not verify the result. Check the conversation before retrying.")
    } finally {
        sending = false
        await refresh()
        $("text").focus()
    }
}
$("composer").onsubmit = event => {
    event.preventDefault()
    send($("text").value.trim())
}
$("choices").onclick = event => {
    if (event.target.tagName === "BUTTON") send(event.target.textContent)
}
refresh()
setInterval(refresh,5000)
