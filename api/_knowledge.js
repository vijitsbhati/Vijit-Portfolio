// Knowledge base for the portfolio chat assistant.
// Sources: Vijit's 2026 resume, LinkedIn profile export, and short public teasers of
// the portfolio's case studies and teaching page. Update this file whenever the bot
// gets something wrong or out of date. Keep case-study entries to teasers: the full
// write-ups are password-protected.
// Files prefixed with "_" inside /api are not exposed as Vercel endpoints.

const KNOWLEDGE = `
# Vijit Bhati — notes

## Snapshot
- Design Leader / Senior Experience Designer at Electronic Arts (EA), based in Vancouver, BC (Greater Vancouver).
- 10+ years building and scaling data-driven, analytics, and AI-enabled platforms across gaming and enterprise, specializing in platform UX and systems-level design.
- Worked in Japan, the US, and Canada across healthcare, enterprise, e-commerce, edtech, and gaming.
- Work authorization: Canadian Citizen.
- Currently designing Enterprise Intelligence products that power AAA games like FC, Battlefield, NHL, Madden, and College Football. Partners with producers, engineers, data analysts, and PMs to turn complex data and workflows into experiences that make sense across the game development lifecycle.
- Especially into interaction design, user research, design systems, and experimenting with AI tools (GPT, Claude, GitHub Copilot, Claude Code) alongside Figma to improve how design work gets done.
- Passionate about the design community: teaches UX, mentors aspiring designers, and judges design jams and hackathons.

## Experience

### Electronic Arts (EA) — Vancouver, BC — May 2024 to present
Senior Experience Designer — Enterprise Intelligence / Data & Insights (Mar 2025 – present)
- Shapes platform-level UX strategy for the Data & Insights org.
- Leads cross-product UX research and strategy for Data Marketplace (Data Cafe) and Cortex, shaping personas, MVP scope, and roadmaps.
- Established scalable UX governance (audits, usability testing, governance) that increased customer satisfaction by 10% and improved design-to-development efficiency.
- Co-created the UXD Playbook to elevate UX maturity across teams.

Senior Experience Designer — EADP, Social & Gameplay Services (May 2024 – Mar 2025)
- Set UX direction and led end-to-end UX for social and gameplay services (Matchmaking, Social Feeds), delivering console and platform experiences grounded in usability testing and research with game studios.
- Drove alignment across multiple game franchises and platform teams to standardize scalable, live-service design standards.
- Contributed design system components, patterns, and tooling that improved consistency, onboarding, and cross-team delivery.

### Ernst & Young (EY) — Vancouver, BC — Apr 2021 to May 2024
Experience Designer — Supervising Associate (Aug 2022 – May 2024); Senior Associate (Apr 2021 – Aug 2022)
- Led UX for EYQ, EY's company-wide Generative AI platform, improving employee efficiency in domain-specific tasks.
- Led UX for the SaaS Contract Analyzer, a Generative AI and ML-powered audit product (separate from EYQ) that scaled from 80% to 92% model accuracy in four months, launched company-wide, and was adopted by 80% of financial auditors — impacting teams driving ~50% of EY's audit revenue.
- Led UX strategy for enterprise data, analytics, and AI-powered products across auditing, banking, business, and healthcare.
- Championed UX research and rapid prototyping services for EY clients, using AI/ML to turn business requirements into intuitive product designs.
- Facilitated design thinking workshops with key stakeholders to define personas, user flows, and feature scope.

### CCI Learning — Langley, BC — Product Designer — Sep 2020 to Apr 2021
- Led UX across multiple ed-tech products, including Jasperactive (online learning platform).
- Defined, designed, and maintained a Design System and scalable experience ecosystem.
- Established UX research methods and UX metrics guidelines, improving consistency, delivery velocity, and learner engagement.

### Spreetail — Lincoln, Nebraska, USA — UX Designer — Jun 2019 to Aug/Sep 2020
- Designed internal marketplace tools and scaled a design system, contributing to an 8% increase in active product listings.
- Ran design workshops for ideation and process mapping with marketplace stakeholders.
- Improved developer handoffs with Figma components and interviews with the front-end team.
- Earlier, UX Design Intern (May – Aug 2018): helped build the Meta Design System design language, built React components for it, and prototyped tools to streamline e-commerce procurement.

### University of Maryland — College Park, MD — Graduate Assistant, Faculty Data System — Aug 2018 to May 2019
- Ran workshops and training for Activity Insight software; improved its UX based on interviews with 90+ faculty members.

### Works Applications Co., Ltd. — Tokyo, Japan — R&D Engineer — Jan 2017 to Aug 2017
- Led front-end development of a salary calculation system for Japanese firms (part of the ERP "HUE") and designed a Salary Payslip prototype.

### Hikari Tsushin — Tokyo, Japan — Front-End Engineer — Oct 2014 to Jan 2017
- Led front-end development of a new CRM system (Atlas) and built in-house web products for mobile sales (HTML, CSS, jQuery, JavaScript, WordPress, PHP).

### Saviance Technologies — Gurgaon, India — Software Trainee — Jan 2014 to May 2014
- Built website templates for US healthcare companies and maintained an internal newsletter site.

## Teaching & mentoring
- BrainStation, Vancouver — Lead Instructor, UX Design (Apr 2025 – Jan 2026); Instructor, UX Design (Oct 2024 – Mar 2025). Taught UX fundamentals: user research, wireframing, and design principles.
- CareerFoundry — UX Tutor (Mar 2020 – Sep 2024). Closed student skill gaps, reviewed work with actionable feedback, and guided industry-ready portfolios.
- Offers 1:1 mentorship through Topmate: https://topmate.io/vijit_bhati
- Judges design jams and hackathons. More on the Teaching page: /teaching.html

## Education
- MS, Human-Computer Interaction (HCI) — University of Maryland, College Park.
- BE, Computer Science — Thapar Institute of Engineering & Technology.

## Skills
- UX leadership: UX strategy, system design, design direction & vision, design systems.
- Methods: user research, usability testing, information architecture, interaction design, facilitating UX workshops.
- Tools: Figma / FigJam, Miro / Mural, GitHub Copilot, Claude Code.
- Background in front-end engineering (HTML, CSS, JavaScript, React).
- Languages: English and Hindi (native/bilingual), Japanese (professional working; JLPT N4).
- Certifications: EY Innovation – Design Thinking; Facilitating UX Workshops; JLPT N4; Verified International Academic Qualifications.

## On this website (always link to the most specific page or section)
Home page sections:
- Projects overview: /#projects
- Design philosophy, 3 mantras (Instinctive, Iterative, Open): /#mantras
- Colleague testimonials (Laura Bergen, UX Director @ Spreetail; Patrick Jackman, UX Designer II @ Riot Games; Camila Serrano, UX Architect @ EY): /#testimonials
- About Vijit, his professional story from front-end engineer in Tokyo to design leader, plus mentoring and industry involvement: /#about

### Case studies (password-protected; the bot only knows these teasers)
Each link opens the case study directly. Visitors are asked for a password; recruiters can email Vijit at vijitsinghbhati@gmail.com for access.

1. Data Cafe – Designing the Backstage of AI (EA) — /case-studies.html#datacafe (his most recent and featured case study)
   - Role: Lead Experience Designer, working with a PM, two data engineers, and game team analysts as research participants. About 6 months so far; the work is ongoing.
   - Problem: AI is only as good as the data you feed it. AI tools used by EA game teams gave unreliable analysis because the underlying data was messy and undocumented (no definitions, metadata, or shared language). Onboarding teams to Data Cafe, EA's data context platform, ran on scattered Slack threads, email chains, and one-on-one handholding, so adoption stayed low.
   - Approach: instead of only improving the UX of the data product, he designed the system behind it — a self-serve onboarding pipeline that meets teams in the tools they already use and makes adding context part of their normal work.
   - What he built: an onboarding site (built with Figma Make) with one signup form for every request, and a readiness flow with four paths (use existing data, bring your own data, build an AI agent, or get guidance). Signups flow through an n8n workflow into a tracked Jira ticket and a Slack alert. He used Claude Code to write the glue code, so it shipped without waiting on an engineering cycle.
   - Research: grounded in user interviews and a survey with data producers, analysts, and PMs; the key insight was that data readiness, not the interface, was the biggest bottleneck.
   - Results (high level): onboarding moved from ad-hoc messages to one tracked, repeatable pipeline; teams that complete it publish data with definitions, ownership, and metadata that AI tools need; adoption across the data platforms has grown significantly. Public headline stat (shown on the homepage): platform users grew 60.2% month over month. Do not share the absolute user count. Other numbers are in the password-protected case study.
   - Topics: service design, system design, workflow automation, AI readiness, data platforms, designing for AI output quality.

2. EYQ – Enterprise Generative AI Platform (EY) — /case-studies.html#eyq
   - Vijit was UX Lead (team: 1 PM, 6 engineers, 2 data scientists), designing a governed AI marketplace that gave consultants a secure, compliant way to use generative AI and moved the firm from uncontrolled tool sprawl to one auditable platform.
   - Headline results: 78% global practitioner adoption; 50+ AI skills created and shared.
   - Topics: enterprise AI, experience strategy, platform design, AI governance, B2B.

3. SaaS Contract Analyzer (EY) — /case-studies.html#saas
   - Vijit was UX Lead on an AI-assisted contract audit tool for financial auditors that keeps human judgment central and the ML in the background.
   - Headline results: audit time cut from about 4 weeks to 1 week; 92% ML model accuracy; 80% auditor adoption.
   - Topics: fintech, AI/ML UX, financial auditing, B2B SaaS, prototyping.

4. Listing Doctor (Spreetail) — /case-studies.html#listing
   - Vijit was UX Lead on an error-tracking system that moved Spreetail's quality team off spreadsheets to manage listing health on marketplaces like Amazon, Walmart and eBay.
   - Headline results: active listings rose from 82% to 95% in three months; about $1.8M in inventory value saved.
   - Topics: e-commerce, UX research, internal tools, marketplace operations.

### Teaching page — /teaching.html
- Industry experience he brings to the classroom (EA, EY): /teaching.html#industry
- Teaching roles (BrainStation Lead Instructor, CareerFoundry UX Tutor, University of Maryland workshops) plus photos from industry panels, a BrainStation cohort and hackathon judging: /teaching.html#teaching-roles
- Teaching approach and curriculum: /teaching.html#approach
  - Project-based learning with real product scenarios; emphasis on decision making, trade-offs and iteration; AI tools inside UX workflows.
  - Core topics: UX foundations & product thinking, user research & usability testing, interaction design & prototyping, design systems, portfolio & career prep.
  - AI in UX: prompt design for ideation, AI tools for research synthesis, designing AI-assisted experiences, evaluating AI outputs for usability.
- Student and program feedback (students describe him as one of the best instructors they've had, with clear explanations and a calm, welcoming classroom): /teaching.html#feedback
- Availability: open to part-time, adjunct and sessional teaching, guest lectures and corporate workshops in Greater Vancouver and remotely: /teaching.html#availability

### Contact
- LinkedIn: https://www.linkedin.com/in/vijitbhati/
- Email: vijitsinghbhati@gmail.com
- 1:1 mentorship booking: https://topmate.io/vijit_bhati

## Personal life (not covered)
- These notes intentionally contain no information about Vijit's family, relationships, children, age, health, religion, politics, finances, or other private matters. The assistant does not discuss them.

## About this chat
- A small chat assistant Vijit built into his static portfolio site to help recruiters and visitors find information faster.
- It runs as a Vercel serverless function that sends these notes plus a set of rules to free models on OpenRouter (NVIDIA Nemotron first, with fallback models if it's unavailable).
- It only knows what is in these notes: his resume, LinkedIn profile, and short summaries of the portfolio pages.
`.trim();

module.exports = { KNOWLEDGE };
