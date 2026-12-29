# Free AI Bots by Veteran Prepper

> **[💖 Help me keep this free - Sponsor Now →](https://github.com/sponsors/venuspcs)**

Free, private, offline-first AI bots by [@VeteranPrepper](https://x.com/VeteranPrepper) (Richard Colbert, disabled Navy veteran).

No paid APIs, no API keys, no subscriptions, no accounts, and no tracking. Each bot runs on your own computer. On first launch it downloads a small local AI model, sized to your machine, and from then on the AI works right on your computer. Everything is free and open source.

- [News Aggregator](#news-aggregator)
- [Savings Finder](#savings-finder)
- [More bots coming](#more-bots-coming)
- [Donate / Support](#donate--support)

---

## News Aggregator

**Your news, your topics, sorted and summarized by a small AI that runs on your computer.**

Pick the topics you care about, like prepping and homesteading, veterans and VA, AI and tech, Linux, ham radio, or your local area. News Aggregator gathers stories from free public RSS and Atom feeds and Google News, removes duplicates, and has the local AI write short summaries. It builds a clean, bookmarkable news page in your browser that keeps itself up to date.

![News Aggregator About page with the Donate button](screenshots/news-aggregator-about-windows.png)

### Features
- Choose your own topics, search words, and words to hide.
- Reads free public feeds politely, with no accounts or keys.
- Local AI summaries, with duplicate stories merged and "also covered by" noted.
- A bookmarkable news page served on your own computer (port 8781) that refreshes on a schedule or when you reload it.
- Story links open in your default browser.
- Runs in the system tray, with an optional start-at-login.
- Dark theme with a high-contrast option.
- Opens to an About page with a Donate section, and keeps a Donate button in the bottom right.

![News Aggregator news page in the browser](screenshots/news-aggregator-news-page.png)

### Downloads

| Platform | File |
|---|---|
| Windows x64 | [NewsAggregator-Setup-1.0.1-x64.exe](https://github.com/venuspcs/free-ai-bots/releases/download/news-aggregator-v1.0.1/NewsAggregator-Setup-1.0.1-x64.exe) (version 1.0.1; the 1.1.0 Windows installer is not built yet) |
| Windows ARM64 | [NewsAggregator-Setup-1.0.1-arm64.exe](https://github.com/venuspcs/free-ai-bots/releases/download/news-aggregator-v1.0.1/NewsAggregator-Setup-1.0.1-arm64.exe) (version 1.0.1; the 1.1.0 Windows installer is not built yet) |
| Linux x86_64 (Flatpak) | [NewsAggregator-1.1.0-x86_64.flatpak](https://github.com/venuspcs/free-ai-bots/releases/download/news-aggregator-v1.1.0/NewsAggregator-1.1.0-x86_64.flatpak) |
| Linux ARM64 | Coming soon |

All files are also on the [Releases page](https://github.com/venuspcs/free-ai-bots/releases).

![News Aggregator on Windows 11 ARM64](screenshots/news-aggregator-about-windows-arm64.png)

### Install
**Windows:** Download the installer for your PC (x64 for most PCs, ARM64 for Windows on ARM). Double-click it and follow the prompts. It installs for your user only, so no admin rights are needed. Windows SmartScreen may warn because the installer is not code-signed yet: click **More info**, then **Run anyway**. For a silent install, run the installer with the /S switch.

**Linux:** Install Flatpak if you don't have it, then run:

    flatpak install --user ./NewsAggregator-1.1.0-x86_64.flatpak

Then start **News Aggregator** from the Start menu or your app menu. On first launch it checks your computer and downloads the AI model automatically (about 0.6 to 2.5 GB). Your news works while it downloads. Your news page is at http://127.0.0.1:8781/ - bookmark it.

### System requirements
- Windows 10 or 11 (x64 or ARM64), or Linux x86_64 with Flatpak.
- 4 GB of RAM minimum; 8 GB or more recommended.
- About 1 GB of disk space for the app, plus 0.6 to 2.5 GB for the AI model.
- Internet is needed for the first model download and to fetch news. After that, the AI runs locally.

### Where data is stored
- Windows: %LOCALAPPDATA%\VeteranPrepper\NewsAggregator
- Linux (Flatpak): ~/.var/app/io.github.venuspcs.NewsAggregator/data/news-aggregator

This folder holds your settings, saved stories, and the AI model.

### Uninstall
- **Windows:** Settings > Apps > Installed apps > News Aggregator > Uninstall (or run Uninstall.exe in %LOCALAPPDATA%\Programs\News Aggregator). Delete the data folder above if you also want to remove the model and saved stories.
- **Linux:** flatpak uninstall io.github.venuspcs.NewsAggregator, then delete the data folder above if you want.

Source code: [news-aggregator/](news-aggregator/)

---

## Savings Finder

**Find the deals, coupons, and sales on the things you actually buy, summarized by a small AI that runs on your computer.**

Pick categories like tools, groceries, or electronics, or name specific items like "cordless drill" or "coffee". Savings Finder searches free public deal feeds, coupons, and sales, pulls out the price, percent off, coupon code, and store, and has the local AI sum each deal up and flag the great ones. It builds a bookmarkable deals page that updates when you change your picks or refresh the page.

![Savings Finder About page with the Donate button](screenshots/savings-finder-about-windows.png)

### Features
- Pick categories or specific items, each with an optional highest price.
- Searches free deal sources such as Slickdeals, DealNews, 9to5Toys, Hip2Save, and Google News, with no paid services.
- Shows price, percent off, coupon code, store, and free shipping on each deal.
- Local AI summaries with "Great deal" and "Good deal" badges.
- Add, pause, or remove picks right from the deals page.
- A bookmarkable deals page on your own computer (port 8782). Deal links open in your default browser.
- Fetches politely, so deal sites are not hammered.
- Opens to an About page with a Donate section, and keeps a Donate button in the bottom right.

![Savings Finder deals page](screenshots/savings-finder-deals-page.png)

### Downloads

| Platform | File |
|---|---|
| Windows x64 | [SavingsFinder-Setup-1.0.0-x64.exe](https://github.com/venuspcs/free-ai-bots/releases/download/savings-finder-v1.0.0/SavingsFinder-Setup-1.0.0-x64.exe) (version 1.0.0; the 1.1.0 Windows installer is not built yet) |
| Windows ARM64 | [SavingsFinder-Setup-1.0.0-arm64.exe](https://github.com/venuspcs/free-ai-bots/releases/download/savings-finder-v1.0.0/SavingsFinder-Setup-1.0.0-arm64.exe) (version 1.0.0; the 1.1.0 Windows installer is not built yet) |
| Linux x86_64 (Flatpak) | [SavingsFinder-1.1.0-x86_64.flatpak](https://github.com/venuspcs/free-ai-bots/releases/download/savings-finder-v1.1.0/SavingsFinder-1.1.0-x86_64.flatpak) |
| Linux ARM64 | Coming soon |

All files are also on the [Releases page](https://github.com/venuspcs/free-ai-bots/releases).

![Savings Finder on Windows 11 ARM64](screenshots/savings-finder-about-windows-arm64.png)

### Install
**Windows:** Download the installer for your PC (x64 for most PCs, ARM64 for Windows on ARM). Double-click it and follow the prompts. It installs for your user only, so no admin rights are needed. Windows SmartScreen may warn because the installer is not code-signed yet: click **More info**, then **Run anyway**. For a silent install, run the installer with the /S switch.

**Linux:** Install Flatpak if you don't have it, then run:

    flatpak install --user ./SavingsFinder-1.1.0-x86_64.flatpak

Then start **Savings Finder** from the Start menu or your app menu. On first launch it checks your computer and downloads the AI model automatically (about 0.6 to 2.5 GB). Your deals work while it downloads. Your deals page is at http://127.0.0.1:8782/ - bookmark it.

Deals come from free public feeds and can expire or change, so always check the price at the store.

### System requirements
- Windows 10 or 11 (x64 or ARM64), or Linux x86_64 with Flatpak.
- 4 GB of RAM minimum; 8 GB or more recommended.
- About 1 GB of disk space for the app, plus 0.6 to 2.5 GB for the AI model.
- Internet is needed for the first model download and to look for deals. After that, the AI runs locally.

### Where data is stored
- Windows: %LOCALAPPDATA%\VeteranPrepper\SavingsFinder
- Linux (Flatpak): ~/.var/app/io.github.venuspcs.SavingsFinder/data/savings-finder

This folder holds your settings, saved deals, and the AI model.

### Uninstall
- **Windows:** Settings > Apps > Installed apps > Savings Finder > Uninstall (or run Uninstall.exe in %LOCALAPPDATA%\Programs\Savings Finder). Delete the data folder above if you also want to remove the model and saved deals.
- **Linux:** flatpak uninstall io.github.venuspcs.SavingsFinder, then delete the data folder above if you want.

Source code: [savings-finder/](savings-finder/)

---

## More bots coming

These are just the first two. More free, private, offline-first bots are on the way, and they will all live on this page. Watch this repo, or follow [@VeteranPrepper on X](https://x.com/VeteranPrepper), to see what's next.

## Donate / Support

These bots are free and open source, built by one disabled Navy veteran with no company behind them. Every model test, bug fix, and new feature costs real money in AI tools and test hardware. If one of these bots saves you time, please chip in. Even $3 keeps the next version coming.

**[Donate on GitHub Sponsors](https://github.com/sponsors/venuspcs)**

## Links
- Website: [veteranprepper.org](https://www.veteranprepper.org)
- X: [@VeteranPrepper](https://x.com/VeteranPrepper)
- GitHub Sponsors: [github.com/sponsors/venuspcs](https://github.com/sponsors/venuspcs)

## License
The bots are free software under the GNU General Public License v3.0 or later. See [LICENSE](LICENSE). The bundled llama.cpp AI engine is under the MIT license; see [LICENSE-llama.cpp](LICENSE-llama.cpp).

## Screenshots (Design Playbook v1.1.0)

| News Aggregator (Light) | News Aggregator (Dark) | Savings Finder (Dark) |
| --- | --- | --- |
| ![News Aggregator Light](docs/screenshots/design-playbook-gate/newsagg-light-1280.png) | ![News Aggregator Dark](docs/screenshots/design-playbook-gate/newsagg-dark-1280.png) | ![Savings Finder Dark](docs/screenshots/design-playbook-gate/savfind-dark-1280.png) |
