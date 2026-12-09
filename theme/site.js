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
        links.set(decodeURIComponent(link.hash.slice(1)), link);
        link.addEventListener("click", () => {
            if (narrow.matches) contents.open = false;
        });
    }
    const observer = new IntersectionObserver(
        (entries) => {
            for (const entry of entries) {
                if (!entry.isIntersecting) continue;
                for (const link of links.values()) link.classList.remove("active");
                links.get(entry.target.id)?.classList.add("active");
            }
        },
        { rootMargin: "-15% 0px -75% 0px" },
    );
    for (const id of links.keys()) {
        const heading = document.getElementById(id);
        if (heading) observer.observe(heading);
    }
})();
