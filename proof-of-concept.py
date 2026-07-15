from seleniumbase import SB

with SB(uc=True, test=True) as sb:
  url = "https://govt.westlaw.com/calregs/Document/I7A6B47D0FD4311ECBA0CE8BD2C3F45C2?viewType=FullText&originationContext=documenttoc&transitionType=StatuteNavigator&contextData=%28sc.Default%29"

  # Open URL with a deliberate disconnect to prevent detection during loading
  sb.uc_open_with_reconnect(url, 4)

  # Interact with the page normally
  sb.click("button.submit-button")
  sb.sleep(10)
