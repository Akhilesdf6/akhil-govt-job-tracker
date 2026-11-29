# AKHIL GOVT JOB TRACKER

A GitHub Actions based monitor for possible Kerala State and Central Government vacancies, with Telegram alerts and a GitHub Pages dashboard.

## What it does
- Checks the configured official recruitment portals twice daily at 08:30 and 19:30 IST (GitHub Actions may delay scheduled starts).
- Finds possible notices across Kerala and Central Government, railways, India Post, public-sector banks, statutory bodies, selected universities and recruitment institutions. Search terms include SSLC-friendly roles such as clerk, LDC, office attendant, last grade, peon, data entry, typist, MTS and railway posts.
- Sends clean Telegram alerts for newly discovered links, including an SC notice classification where explicit wording is found.\n- Adds an SC-focused dashboard filter for SC-only, SC/ST special recruitment and SC backlog/reservation mentions. Kerala Scheduled Caste Development Department is included as a monitored source.
- Publishes scan results to the dashboard: https://akhilesdf6.github.io/akhil-govt-job-tracker/

## Required GitHub Actions secrets
Repository → Settings → Secrets and variables → Actions:
- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID

Never place the bot token in source code or send it in chat. Start your bot with /start before testing personal chat alerts.

## Run
Repository → Actions → Government Job Scan → Run workflow.

## Enable the dashboard
Repository → Settings → Pages → Build and deployment → Source: **GitHub Actions**. The Pages workflow will then deploy the `docs` folder.

## Important eligibility note
This is a broad notice-discovery system, not a legally reliable eligibility decision engine. It does not parse every notification PDF or certify age, category reservation/relaxation, qualification, district, physical standards, fee exemption or deadline. The user's +2 is in progress, so roles requiring a completed Plus Two must not be treated as eligible until the qualification is passed. DTP diploma acceptance depends on each notice. Check every linked official notification; keyword matches are not proof of eligibility. SC labels are based only on wording visible in the scraped page/card text. Important eligibility details may be inside linked PDFs, so a notice may be missed or classified as requiring manual verification. SC reservation in a general vacancy does not mean the post is SC-only. Coverage is broad but not exhaustive, and source websites may change or block automated access.

Sources: https://www.keralapsc.gov.in/ · https://ssc.gov.in/ · https://rrb.indianrailways.gov.in/ · https://www.indiapost.gov.in/
