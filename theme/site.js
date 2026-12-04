// Website behaviour: copy buttons on commands and the current chapter highlighted in the sidebar.
(() => {
    const labels = document.body.dataset;

    for (const cell of document.querySelectorAll("table.commands td.cmd")) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "copy";
        button.textContent = labels.copy;
        button.addEventListener("click", async () => {
            const code = cell.querySelector("code");
            if (!code) return;
            try {
                await navigator.clipboard.writeText(code.textContent.trim());
                button.textContent = labels.copied;
                button.classList.add("done");
                setTimeout(() => {
                    button.textContent = labels.copy;
                    button.classList.remove("done");
                }, 1500);
            } catch {
                button.textContent = "×";
            }
        });
        cell.append(button);
    }

    const links = new Map();
    for (const link of document.querySelectorAll(".sidebar a[href^='#']")) {
        links.set(decodeURIComponent(link.hash.slice(1)), link);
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
