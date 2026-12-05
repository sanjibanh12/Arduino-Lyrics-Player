
browser.runtime.onMessage.addListener((message, sender) => {

    if (message.type !== "VIDEO_UPDATE") {
        return;
    }

    const data = {
        ...message.data,
        tabId: sender.tab?.id ?? -1
    };

    fetch("http://127.0.0.1:8765/video", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    }).catch(error => {
        console.error(
            "Lyrics server connection failed:",
            error
        );
    });
});

