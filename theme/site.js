// Website behaviour: the theme a reader picks, a copy button on each command, the contents closed on a
// narrow screen, and the chapter being read marked in the contents. The page of a chapter names it in
// its contents itself (build.py): the script only keeps it in sight.
(() => {
    const labels = document.body.dataset;

    // The switch of the top bar: light, dark, or the theme of the system. The page follows the system
    // until a reader picks light or dark: the browser keeps that choice, and the page applies it
    // before it is drawn (build.py). The system is picked by keeping nothing: the page follows it
    // again. Without this script there is no choice to press: the switch stays hidden.
    const root = document.documentElement;
    const themes = document.querySelector(".themes");
    if (themes) {
        const system = window.matchMedia("(prefers-color-scheme: dark)");
        const show = () => {
            const chosen = root.dataset.theme || "system";
            for (const choice of themes.querySelectorAll(".theme")) {
                choice.setAttribute("aria-pressed", String(choice.dataset.theme === chosen));
            }
            // the bar of the browser of a phone takes the colour of the page
            const surface = getComputedStyle(root).getPropertyValue("--surface").trim();
            for (const meta of document.querySelectorAll('meta[name="theme-color"]')) {
                meta.content = surface;
            }
        };
        themes.addEventListener("click", (event) => {
            const choice = event.target.closest(".theme");
            if (!choice) return;
            const theme = choice.dataset.theme;
            if (theme === "system") delete root.dataset.theme;
            else root.dataset.theme = theme;
            try {
                if (theme === "system") localStorage.removeItem("theme");
                else localStorage.setItem("theme", theme);
            } catch {
                // a browser that keeps nothing: the theme lasts as long as the page
            }
            show();
        });
        system.addEventListener("change", show);
        themes.hidden = false;
        show();
    }

    // The icons of a copy button, each a line drawn in a square of 16. A word, as before, has another
    // width in each language: «Копировать» covered the end of a command.
    const ICONS = {
        // the sheet behind, then the sheet in front
        copy:
            "M10.5 5.5V4A1.5 1.5 0 0 0 9 2.5H4A1.5 1.5 0 0 0 2.5 4v5A1.5 1.5 0 0 0 4 10.5h1.5" +
            "M7 5.5h5A1.5 1.5 0 0 1 13.5 7v5a1.5 1.5 0 0 1-1.5 1.5H7A1.5 1.5 0 0 1 5.5 12V7" +
            "A1.5 1.5 0 0 1 7 5.5Z",
        copied: "M3 8.5l3.2 3.2L13 5",
        failed: "M4 4l8 8M12 4l-8 8",
    };
    const draw = (button, icon) => {
        button.innerHTML = `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="${ICONS[icon]}"/></svg>`;
    };

    // what a screen reader hears after a copy: the icon of a button changes without a word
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
        button.title = labels.copy;
        draw(button, "copy");
        // hundreds of buttons named "Copy" cannot be told apart: each one names its command
        button.setAttribute("aria-label", `${labels.copy}: ${command}`);
        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(command);
                draw(button, "copied");
                button.title = labels.copied;
                button.classList.add("done");
                status.textContent = `${labels.copied}: ${command}`;
            } catch {
                // the browser refused the clipboard: a cross says so, and the button can be pressed again
                draw(button, "failed");
            }
            setTimeout(() => {
                draw(button, "copy");
                button.title = labels.copy;
                button.classList.remove("done");
                status.textContent = "";
            }, 1500);
        });
        cell.append(button);
    }

    const sidebar = document.querySelector(".sidebar");
    const contents = sidebar?.querySelector("details");
    if (!sidebar || !contents) return;

    // Below this width the contents are a block above the page (screen.css): closed until asked for.
    // The page closes them itself, in a line of script right under them, before a phone draws the
    // text: closed only here, at the end of the page, they moved every line already drawn. Here they
    // are set again, which changes nothing unless the window took another width while the page loaded.
    const narrow = window.matchMedia("(max-width: 960px)");
    const fold = () => {
        contents.open = !narrow.matches;
    };
    fold();
    narrow.addEventListener("change", fold);

    // beside the page the contents scroll on their own: a marked chapter stays in sight
    const keep = (link) => {
        if (narrow.matches) return;
        const frame = sidebar.getBoundingClientRect();
        const box = link.getBoundingClientRect();
        if (box.top < frame.top || box.bottom > frame.bottom) {
            sidebar.scrollTop += box.top - frame.top - frame.height / 2;
        }
    };
    // the page of a chapter: its line of the contents already says so
    const here = sidebar.querySelector('[aria-current="page"]');
    if (here) keep(here);

    // The anchors of the page itself: every chapter on the page of the whole cheat sheet, the
    // chapters of the appendix on its page, none on the page of a chapter.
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
    if (!headings.length) return;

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
        // the chapters above the one being read are commits already made
        const reached = headings.indexOf(current);
        for (const [index, passed] of headings.entries()) {
            links.get(passed).classList.toggle("done", index < reached);
        }
        const link = links.get(current);
        if (!link) return;
        link.classList.add("active");
        link.setAttribute("aria-current", "location");
        keep(link);
    };
    // a browser sends one scroll event per frame at most: nothing to slow down here
    window.addEventListener("scroll", mark, { passive: true });
    window.addEventListener("resize", mark);
    mark();
})();
