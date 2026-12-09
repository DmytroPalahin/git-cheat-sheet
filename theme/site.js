// Website behaviour: a copy button on each command, the contents closed on a narrow screen, and the
// current chapter marked in the contents.
(() => {
    const labels = document.body.dataset;

    // what a screen reader hears after a copy: the text of a button changes without a word
    const status = document.createElement("div");
    status.className = "visually-hidden";
    status.setAttribute("role", "status");
    document.body.append(status);

    for (const cell of document.querySelectorAll("table.commands td.cmd")) {
        const code = cell.querySelector("code");
        if (!code) continue;
        const command = code.textContent.trim();
        const button = document.createElement("button");
        button.type = "button";
        button.className = "copy";
        button.textContent = labels.copy;
        // hundreds of buttons named "Copy" cannot be told apart: each one names its command
        button.setAttribute("aria-label", `${labels.copy}: ${command}`);
        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(command);
                button.textContent = labels.copied;
                button.classList.add("done");
                status.textContent = `${labels.copied}: ${command}`;
                setTimeout(() => {
                    button.textContent = labels.copy;
                    button.classList.remove("done");
                    status.textContent = "";
                }, 1500);
            } catch {
                button.textContent = "×";
            }
        });
        cell.append(button);
    }

    const sidebar = document.querySelector(".sidebar");
    const contents = sidebar?.querySelector("details");
    if (!sidebar || !contents) return;

    // below this width the contents are a block above the page (screen.css): closed until asked for
    const narrow = window.matchMedia("(max-width: 960px)");
    const fold = () => {
        contents.open = !narrow.matches;
    };
    fold();
    narrow.addEventListener("change", fold);

    const links = new Map();
    for (const link of sidebar.querySelectorAll("a[href^='#']")) {
        const heading = document.getElementById(decodeURIComponent(link.hash.slice(1)));
        if (!heading) continue;
        links.set(heading, link);
        link.addEventListener("click", () => {
            if (narrow.matches) contents.open = false;
        });
    }
    const headings = [...links.keys()];

    // The current chapter is the last heading that passed under the top bar. A band of the window, as
    // before, missed a short chapter on a tall window: its heading never entered the band.
    const LINE = 96;
    let current = null;
    const mark = () => {
        let heading = null;
        for (const candidate of headings) {
            if (candidate.getBoundingClientRect().top > LINE) break;
            heading = candidate;
        }
        // at the end of the page the last headings never reach the line
        const page = document.documentElement;
        if (window.innerHeight + window.scrollY >= page.scrollHeight - 2) heading = headings.at(-1);
        if (heading === current) return;
        links.get(current)?.classList.remove("active");
        links.get(current)?.removeAttribute("aria-current");
        current = heading;
        const link = links.get(current);
        if (!link) return;
        link.classList.add("active");
        link.setAttribute("aria-current", "location");
        if (narrow.matches) return;
        // the contents scroll on their own beside the page: keep the marked chapter in sight
        const frame = sidebar.getBoundingClientRect();
        const box = link.getBoundingClientRect();
        if (box.top < frame.top || box.bottom > frame.bottom) {
            sidebar.scrollTop += box.top - frame.top - frame.height / 2;
        }
    };
    // a browser sends one scroll event per frame at most: nothing to slow down here
    window.addEventListener("scroll", mark, { passive: true });
    window.addEventListener("resize", mark);
    mark();
})();
