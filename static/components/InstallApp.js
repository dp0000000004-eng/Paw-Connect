document.addEventListener("DOMContentLoaded", () => {
    const installLink = document.getElementById("installAppLink");
    if (!installLink) return;

    let installPrompt = null;
    const isStandalone =
        window.matchMedia("(display-mode: standalone)").matches ||
        window.navigator.standalone === true;

    if (isStandalone) installLink.hidden = true;

    window.addEventListener("beforeinstallprompt", (event) => {
        event.preventDefault();
        installPrompt = event;
    });

    window.addEventListener("appinstalled", () => {
        installPrompt = null;
        installLink.hidden = true;
    });

    installLink.addEventListener("click", async (event) => {
        event.preventDefault();

        if (!installPrompt) {
            const instructions = /iphone|ipad|ipod/i.test(window.navigator.userAgent)
                ? "To install PawConnect on iPhone or iPad, tap Share, then Add to Home Screen."
                : "To install PawConnect, open your browser menu and choose Install app or Add to Home Screen.";
            window.alert(instructions);
            return;
        }

        const prompt = installPrompt;
        installPrompt = null;
        await prompt.prompt();
        await prompt.userChoice;
    });
});
