function revealPasswords() {
  const passwordInputs = document.querySelectorAll('input[type="password"]')
  passwordInputs.forEach((input) => {
    input.type = "text"
  })
}

chrome.action.onClicked.addListener(async (tab) => {
  if (!tab.id) {
    return
  }

  await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: revealPasswords
  })
})
