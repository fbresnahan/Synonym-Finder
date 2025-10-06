chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type === "CHECK_WORDS") {
        const inputText = message.text;

        // Mocking the suggestions logic
        const suggestions = inputText.split(" ").map(word => word + "_suggestion");
        
        sendResponse({ suggestions: suggestions });
    }
});
