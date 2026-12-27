"""Run from repo root. Edit sessions here, then run python .github/education.py."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json, re
from html import escape
from xml.etree import ElementTree as ET

base = 'https://jarretaorcutt.github.io/'
catalog = 'https://www.tmcc.edu/educational-programs-inspiring-community'
sessions = [
    ('36526','2027-02-20','Online'),
    ('36527','2027-04-24','TMCC Meadowood Center, Reno'),
]
# These two 9 a.m. Pacific sessions have different UTC offsets.
offsets = {'36526':'-08:00','36527':'-07:00'}
course = 'AI: Workflows, GPTs, and Intelligent Agents'
person = {'@type':'Person','@id':base+'#person','name':'Jarret Orcutt','url':base}
hub = 'ai-classes/'
detail = hub+'workflows-gpts-agents/'
job = hub+'job-search/'
demo = 'ai-demos/'
private = 'ai-tutoring/'
instances, rows = [], []
for code, date, place in sessions:
    start = datetime.fromisoformat(date+'T09:00:00'+offsets[code])
    if datetime.now(timezone.utc) >= start:
        continue
    url = f'https://truckee.augusoft.net/connect/ClassInfo/ClassInformation?int_class_id={code}&int_category_id=0&int_sub_category_id=0&int_catalog_id=0'
    online = place=='Online'
    instances.append({'@type':'CourseInstance','@id':base+detail+'#section-'+code,
        'name':course,'courseMode':'online' if online else 'onsite','url':url,
        'startDate':start.isoformat(),'endDate':(start+timedelta(hours=6)).isoformat(),
        'instructor':person,'location':{'@type':'VirtualLocation','url':url} if online else
        {'@type':'Place','name':'TMCC Meadowood Center','address':{'@type':'PostalAddress',
        'addressLocality':'Reno','addressRegion':'NV','addressCountry':'US'}},
        'offers':{'@type':'Offer','price':'99.00','priceCurrency':'USD','url':url}})
    rows.append(f"""<div class="slot" data-start="{start.isoformat()}">
      <div><time datetime="{date}">{start.strftime('%A, %B %d, %Y')}</time>9 a.m. to 3 p.m. Pacific</div>
      <div><strong>{place}</strong>$99 tuition · Section {code}</div>
      <a class="btn" data-section="{code}" href="{escape(url)}">Register at TMCC <span aria-hidden="true">↗</span></a>
    </div>""".replace('class="btn"',f'class="btn" aria-label="Register at TMCC for {place} on {date}"'))
dates = f"""<section id="dates"><h2>Choose a class date</h2>
{''.join(rows)}
<p id="empty" {'hidden' if rows else ''}>No upcoming dates are listed here. Check the TMCC catalog for the next session.</p>
<p>TMCC handles enrollment. Check <a href="{catalog}">TMCC EPIC</a> for current availability and any schedule changes.</p></section>"""
schema = {'@type':'Course','@id':base+detail+'#course','url':base+detail,'name':course,
          'description':'Build a reusable AI workflow for research, planning or project organization.',
          'provider':{'@type':'CollegeOrUniversity','name':'Truckee Meadows Community College','url':'https://www.tmcc.edu/'},
          'coursePrerequisites':'Basic experience with an AI tool'}
if instances:
    schema['hasCourseInstance']=instances

template = Path('projects/index.html').read_text(encoding='utf8')
footer = template[template.index('<footer>'):]
header = template[template.index('<header'):template.index('</header>')+9].replace('../','/').replace('href="./" aria-current="page"','href="/projects/"')
fonts = template[template.index('<link rel="preconnect"'):template.index('<link rel="stylesheet" href="../assets')]
guides=json.loads(Path('.github/guides.json').read_text(encoding='utf8'))
guide_routes=[private+g[0]+'/' for g in guides]
topics='<section id="topics"><h2>What would you like to work on?</h2><div class="topics">'+''.join(
    f'<a href="/{private}{g[0]}/"><strong>{g[2]} →</strong><span>{g[4]}</span></a>' for g in guides)+'</div></section>'
choices=''.join(f'<label><input type="radio" name="topic" data-topic="{g[0]}" value="{escape(g[11])}" {"checked" if i==0 else ""}>{g[2]}</label>' for i,g in enumerate(guides))
record='projects/nevada-prison-record/'
systems='consulting/'
def page(path,title,desc,label,heading,intro,content):
    dest=Path(path)
    dest.mkdir(parents=True,exist_ok=True)
    url=base+path
    crumbs=[('Jarret Orcutt',base)]
    if path in (detail,job):
        crumbs.append(('AI classes',base+hub))
    if path in guide_routes:
        crumbs.append(('AI tutoring',base+private))
    if path==record:
        crumbs.append(('Projects',base+'projects/'))
    crumbs.append((heading,url))
    graph=[{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(n,u) in enumerate(crumbs,1)]},
           {'@type':'WebPage','url':url,'name':title,'author':person,'description':desc}]
    if path in guide_routes:
        graph[1].update({'@type':'Article','headline':heading,'mainEntityOfPage':url,'image':base+'assets/ai-private.png'})
    if path==private:
        graph.append({'@type':'Service','name':heading,'url':url,'provider':person,
                      'serviceType':['Private AI tutoring','AI consulting'],'description':desc})
    if path==systems:
        graph.append({'@type':'Service','name':'Independent systems and policy consulting',
                      'provider':person,'url':url,'description':desc,'serviceType':['Process automation','Operational continuity','Policy research']})
    if path==record:
        graph[1]['about']={'@type':'WebSite','name':'Nevada Prison Record','url':'https://jarretaorcutt.github.io/nevada-prison-record/'}
    if path==detail:
        graph.append(schema)
    if path==hub:
        graph[1]['about']={'@id':base+detail+'#course','@type':'Course','name':course,'url':base+detail}
    data=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)
    nav=header.replace('href="/ai-classes/"','href="/ai-classes/" aria-current="page"') if path==hub else header
    if path==private:
        nav=nav.replace('href="/ai-tutoring/"','href="/ai-tutoring/" aria-current="page"')
    if path==systems:
        nav=nav.replace('href="/consulting/"','href="/consulting/" aria-current="page"')
    trail=' / '.join(f'<a href="{u}">{n}</a>' for n,u in crumbs[:-1])
    crosslink = '<p><a href="/ai-tutoring/">Independent lessons with Jarret</a> are separate from TMCC courses.</p>' if path==demo else ''
    html=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="author" content="Jarret Orcutt">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#0b5563">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{base}assets/ai-class.png">
<meta property="og:image:alt" content="Jarret Orcutt, applied AI classes in Reno and online">
<meta name="twitter:card" content="summary_large_image">
{fonts}<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/learn.css">
<script type="application/ld+json">{data}</script>
<script src="/assets/learn.js" defer></script>
</head>
<body class="learn">
<div class="band"><div class="in">
{nav}
<div class="intro"><div class="label">{label}</div>
<h1>{heading}</h1>{intro}</div></div></div>
<main class="in">
{content}
{crosslink}
<p class="trail">{trail} / {heading}</p>
</main>
{footer}"""
    if path==record:
        html=html.replace('ai-class.png','record.png').replace('Jarret Orcutt, applied AI classes in Reno and online','Nevada Prison Record · Jarret Orcutt')
    if path in (private,systems) or path in guide_routes:
        html=html.replace('ai-class.png','ai-private.png').replace('Jarret Orcutt, applied AI classes in Reno and online','Private AI tutoring and consulting with Jarret Orcutt')
    (dest/'index.html').write_text(html,encoding='utf8')

page(hub,'AI Classes in Reno, NV and Online | Jarret Orcutt',
     'Learn AI workflows, custom GPTs and intelligent agents with Jarret Orcutt through TMCC EPIC. Compare Reno and online sessions and register with the college.',
     'Jarret Orcutt · Reno, Nevada','AI classes in Reno and online',
     """<p>Bring a recurring task to a Saturday class at Truckee Meadows Community College. Build a reusable AI project with me through TMCC EPIC, online or at the Meadowood Center in Reno.</p>
<div class="btns"><a class="btn hot" href="#dates">TMCC dates and registration</a><a class="btn" href="/ai-classes/workflows-gpts-agents/">What to expect</a></div>""",
     f"""<section><h2>Who teaches AI in Reno?</h2><p>I’m Jarret Orcutt. I teach through EPIC, the community education program at Truckee Meadows Community College. If you’re opening ChatGPT for the first time, start with <a href="/ai-tutoring/chatgpt-for-beginners/">a beginner exercise</a>. If you’ve used AI and want to build a reusable project, choose a group session below.</p><h2>{course}</h2><p>A six-hour TMCC EPIC class for people who have already used an AI tool and want to build a repeatable process. Both formats cover the same material. <a href="/{detail}">See what you’ll build and what to bring.</a></p></section>
{dates}
<div class="pair"><section><h2>Meet your instructor</h2><p>I’m Jarret Orcutt. At TMCC, I work with people moving from education into employment. I also build tools like <a href="https://jarretaorcutt.github.io/fair-hire-radar/">Fair Hire Radar</a>. My starting question in class is simple. Which part of your work takes longer than it should?</p>
<p><a href="/cv/">Read my CV</a> · <a href="/projects/">Explore my projects</a></p>
<p><a href="https://www.ccdaily.com/2024/05/riding-the-ai-tidal-wave/">Community College Daily</a> covered how I used AI to teach English at TMCC.</p></section>
<section><h2>Practice before class</h2><p>Try turning rough notes into an action plan. See how a missing deadline can become an invented promise, then fix the instructions.</p>
<p><a href="/ai-demos/">Try the workflow exercise</a></p>
<p>Looking for my employment workshop? <a href="/{job}">Explore AI for job searches.</a></p></section></div>""")
page(detail,course+' | TMCC EPIC with Jarret Orcutt',
     'Explore the six-hour TMCC EPIC course on building reusable AI workflows. Review prerequisites, an example project and registration options in Reno and online.',
     'TMCC EPIC · Noncredit · Jarret Orcutt',course,
     """<p>Learn to give an AI tool a recurring job, define the result you need and check its work before you use it.</p><a class="btn hot" href="#dates">Choose a session</a>""",
     f"""<div class="pair"><section><h2>What you’ll build</h2><p>Leave with at least one working AI project or workflow. You’ll explore how custom GPTs and task-based agents can support research, planning, writing and project organization.</p></section>
<section><h2>What to bring</h2><p>Some experience with an AI tool will help you follow along. TMCC recommends a charged laptop and access to a tool such as ChatGPT, Claude or Gemini. Bring a fictional or public example of a task you want to improve.</p></section></div>
{dates}
<section class="tint"><div class="label">Example project</div><h2>A weekly project brief</h2>
<ol><li>Collect the week’s decisions, tasks and unresolved questions.</li><li>Tell the tool which fields to extract and when to leave a field blank.</li><li>Check each claim against the notes. Keep responsibility for deadlines and decisions with a person.</li><li>Save the instructions and test them against a second week of notes.</li></ol>
<a href="/ai-demos/">Practice with sample notes</a></section>
<section><h2>Before you enroll</h2>
<details><summary>Is this a first introduction to AI?</summary><p>The course assumes you’ve tried basic prompts. Practice asking a tool to summarize a short public document and checking its answer before class.</p></details>
<details><summary>Do I attend both sessions?</summary><p>No. Each offering is one six-hour Saturday class. Choose one format when you register.</p></details>
<details><summary>Where do I pay?</summary><p>Registration and payment take place on TMCC’s website. This personal site does not collect enrollment information.</p></details>
</section>""")

page(job,'Using AI to Land a Job Faster | Jarret Orcutt, Reno',
     'Practice matching a résumé to a job posting with a worked example from Jarret Orcutt. Find TMCC EPIC workshop information and current AI classes.',
     'Job search · Workshop resource','Using AI to Land a Job Faster',
     """<p>Start with the experience you can prove. Use AI to find connections to a job posting and flag the gaps you still need to address.</p><a class="btn hot" href="/ai-classes/#dates">See current AI classes</a>""",
     f"""<section><h2>Workshop availability</h2><p>TMCC EPIC announced this workshop for job seekers. I don’t have a new date listed here for this workshop. Check <a href="{catalog}">TMCC EPIC</a> for openings or read <a href="https://www.linkedin.com/posts/truckee-meadows-community-college_ai-can-write-a-r%C3%A9sum%C3%A9-but-do-you-know-how-activity-7500937969558675456-O-Ae">TMCC’s workshop announcement</a>.</p></section>
<section class="tint"><div class="label">Five-minute exercise</div><h2>Find the evidence behind a résumé bullet</h2>
<p><strong>Job requirement</strong> &nbsp; Coordinate schedules and resolve coverage gaps.</p>
<p><strong>Applicant’s notes</strong> &nbsp; I posted the weekly rota for eight volunteers. When someone called out, I asked other volunteers to cover.</p>
<p><strong>Try this instruction</strong></p><blockquote>Use only my notes. Draft one résumé bullet that addresses the requirement. List any claims you couldn’t verify and ask one question that would make the bullet stronger.</blockquote>
<p><strong>A supported answer</strong> &nbsp; Published weekly schedules for eight volunteers and arranged coverage for absences.</p>
<p>Could the applicant claim a 30% improvement in attendance? The notes give no evidence for that figure. Check every number before using a draft. Remove contact details and sensitive information before sharing examples with a tool.</p></section>
<section><h2>Take the next step</h2><p>Use the same approach to prepare interview examples. For each skill, describe a situation, your action and a result you can verify.</p><a href="/ai-classes/workflows-gpts-agents/">Learn to build a reusable workflow in my separate AI course</a></section>""")
page(demo,'Interactive AI Workflow Exercise | Jarret Orcutt',
     'Turn meeting notes into an action plan, catch a made-up deadline and copy a reusable prompt. A free browser exercise for Jarret Orcutt’s AI classes.',
     'Practice lab · About two minutes','Can you spot the invented deadline?',
     """<p>Test how a small change to your instructions affects a project brief. This exercise uses written examples. It runs in your browser without calling an AI service.</p><a class="btn" href="/ai-classes/">Explore AI classes</a>""",
     """<section><h2>Start with the meeting notes</h2><p>“Maya will send the room request by Tuesday. Luis will draft the flyer. We want to open registration Friday if the room is confirmed.”</p></section>
<div class="pair"><section><h2>Build your instructions</h2>
<form id="lab"><fieldset><legend>What should the tool return?</legend>
<label><input type="radio" name="format" value="list" checked>Task list</label>
<label><input type="radio" name="format" value="email">Email to the team</label></fieldset>
<fieldset><legend>How should it handle gaps?</legend>
<label><input type="checkbox" id="missing">Flag missing deadlines</label>
<label><input type="checkbox" id="condition">Keep tentative plans conditional</label></fieldset></form>
<noscript>Enable JavaScript to compare examples. Luis has no deadline, and Friday depends on room confirmation.</noscript>
</section>
<section class="tint" aria-live="polite"><div class="label">Sample result</div><output id="sample" for="missing condition">Maya — Room request by Tuesday.
Luis — Flyer by Thursday.
Registration opens Friday.</output><div id="feedback">Thursday is invented. Friday depends on room confirmation.</div></section></div>
<section><h2>Your reusable prompt</h2><output id="prompt">Turn the meeting notes into a task list. Include each owner and action.</output>
<button id="copy" class="btn dark" hidden>Copy prompt</button> <span role="status" id="status"></span>
<p>Before sending anything, compare every name, date and commitment with the original notes. Try the same prompt on a second example and see what it misses.</p></section>
<section class="tint"><h2>Bring your own recurring task</h2><p>In my TMCC EPIC course, you’ll build a workflow you can use after class.</p><a class="btn hot" href="/ai-classes/#dates">Find a class in Reno or online</a></section>""")

page(private,'Private AI Tutoring and Consulting in Reno, NV | Jarret Orcutt',
     'Learn ChatGPT, Google Gemini, Claude Code, Codex, Google Antigravity and GitHub with Jarret Orcutt in Reno. Bring your own project for one-on-one coaching.',
     'Jarret Orcutt · Independent instruction · Reno, Nevada','Private AI tutoring and consulting',
     """<p>Bring me the thing you’ve been trying to build. We can start with a first question in ChatGPT or Gemini, or sit down with your code and work through a release together.</p>
<div class="btns"><a class="btn hot" href="#topics">Choose a topic</a><a class="btn" href="https://www.linkedin.com/in/jarret-orcutt/">Contact me on LinkedIn ↗</a></div><p><small>I offer these lessons independently. TMCC courses and registration are separate.</small></p>""",
     f"""{topics}<section class="tint"><div class="label">Beyond a single task</div><h2>What would you like to build?</h2>
<p>I can teach you to coordinate coding agents, connect tools and document the system so another person can run it. For an example, see how <a href="/projects/nevada-prison-record/">Nevada Prison Record</a> connects a visual story to source documents.</p>
<a href="/consulting/">Explore systems, automation and policy consulting</a></section><div class="pair"><section><h2>Learn a skill</h2><p>If you’re new to AI, we can start with the first question you want to ask. If you’re already using ChatGPT, we can look at a prompt that keeps going wrong and figure out why.</p><p>For example, bring two drafts of an email. We can identify what sounds like you, write instructions to keep that voice and test them on a third example.</p></section>
<section><h2>Work through a project</h2><p>For consulting, start with a task that eats up your week. We can map the steps, decide where AI would help and build a way to check the result.</p><p>For example, we could turn meeting notes into a weekly project update that flags missing dates and leaves decisions with you. <a href="/ai-demos/">Try the exercise.</a></p></section></div>
<section class="tint" id="start"><div class="label">Getting started</div><h2>What do you want to do?</h2>
<p>Choose a starting point to draft a message. Copy it, add a sentence about your goal and send it to me on LinkedIn. Leave out private documents and client information.</p>
<form id="interest"><fieldset><legend>I’d like help with</legend>
{choices}</fieldset></form>
<output aria-live="polite" id="message">Hi Jarret, I’m interested in working one on one. Could we discuss my project, your availability and rates?</output>
<div class="btns"><button class="btn dark" id="draft" hidden>Copy message</button><a class="btn hot" href="https://www.linkedin.com/in/jarret-orcutt/">Open my LinkedIn profile ↗</a></div><span id="copied" role="status"></span></section>
<section><h2>Prefer a group class?</h2><p>I offer private tutoring and consulting independently. TMCC handles its own classes, tuition and registration.</p>
<a href="/ai-classes/#dates">Compare the online and Reno classes at TMCC</a> · <a href="/projects/">Explore my projects</a> · <a href="/cv/">Read my CV</a></section>""")

for slug,title,heading,lead,example,scenario,issue,tip,prompt,test,help_text,topic,reference,reference_label,related in guides:
    adjacent=next(g[2] for g in guides if g[0]==related)
    inquiry=f'/{private}?topic={slug}#start'
    page(private+slug+'/',title+' | Jarret Orcutt',lead,
        'Jarret Orcutt · One-on-one AI help · Reno, NV',heading,
        f"""<p>{lead}</p><div class="btns"><a class="btn hot" href="{inquiry}">Ask about private help</a>
        <a class="btn" href="#exercise">Try it yourself</a></div>""",
        f"""<div class="pair" id="exercise"><section><h2>{example}</h2><p>{scenario}</p></section>
        <section><h2>{issue}</h2><p>{tip}</p></section></div>
        <section class="tint"><div class="label">A prompt to try with the example</div>
        <p id="example-prompt">{prompt}</p>
        <button type="button" id="copy-example" class="btn dark" hidden>Copy example and prompt</button>
        <span role="status" id="example-status"></span><p><strong>Check the result.</strong> {test}</p></section>
        <section><h2>How I can help you one on one</h2><p>{help_text}</p>
        <p><a class="btn hot" href="{inquiry}">Plan a session with Jarret</a></p>
        <p>This is an independent lesson. For a separate group course on workflows and GPTs, <a href="/ai-classes/#dates">see the TMCC course description and dates</a>.</p></section>
        <section><h2>Keep exploring</h2><ul><li><a href="{reference}">{reference_label}</a></li>
        <li><a href="/{private}{related}/">{adjacent}</a></li>
        <li><a href="/ai-tutoring/#topics">Compare all tutoring topics</a></li></ul></section>""")

# The diagram is navigation, not a chart. Keep the public Record independent.
records = 'https://jarretaorcutt.github.io/nevada-prison-record/'
sections = [('People','people'),('Prisons','prisons'),('Deaths in custody','deaths-in-custody'),
            ('Money','money'),('Staff','staff'),('Parole','parole'),('Education','education'),
            ('Laws','laws'),('Board','board-of-prison-commissioners'),('Documents','documents'),('History','history')]
def strand(i,label,slug):
    bend = (i-5)*4
    curve=f'M 0 14 C 95 {14+bend} 150 {14-bend} 240 14 S 390 {14+bend} 480 14'
    return f"""<a href="{records}{slug}/"><span>{label}</span>
    <svg aria-hidden="true" viewBox="0 0 480 28" preserveAspectRatio="none">
    <path d="{curve}" fill="none" stroke="currentColor" stroke-width="9" stroke-dasharray="12 3"/>
    </svg><span aria-hidden="true">↗</span></a>"""
paths=''.join(strand(i,*row) for i,row in enumerate(sections))
page(record,'Nevada Prison Record | Interactive Public Data by Jarret Orcutt',
     'Explore eleven linked sections of Nevada prison history, public data and source documents. Jarret Orcutt explains the design and how to check a figure.',
     'Independent project · Public records and interactive design','Nevada Prison Record',
     f"""<p>What did Nevada spend on its prisons, who was there and what was happening in the same year? I built Nevada Prison Record so a reader could follow a question across those records and get back to the source.</p>
     <div class="btns"><a class="btn hot" href="{records}">Explore the live strands ↗</a><a class="btn" href="#read">How to read the record</a></div>""",
     f"""<section class="pair" id="read"><div><h2>Eleven strands, one record</h2>
     <p>On the live site, each strand represents a different part of the public record. Move across one to set off a wave. Scroll and the pieces settle into charts. Pick a subject here to go straight to its records.</p>
     <p>These lines are a directory. Their shapes don’t encode values.</p>
     <p><a href="{records}map/">View the statewide map and films</a> · <a href="{records}nsp-timeline/">Follow Nevada State Prison year by year</a></p></div>
     <div class="strands">{paths}</div></section>
     <section class="tint"><div class="label">Try a research question</div><h2>Did more people have access to education?</h2>
     <p>Start with <a href="{records}education/">Education</a>. Pick two years and write down what each figure counts. Look for the difference between people, enrollments and completions. In <a href="{records}people/">People</a>, check whether the population covers the same dates and facilities.</p>
     <p>Follow a figure back to its source. If the two years use different definitions, report that difference before drawing a conclusion.</p></section>
     <div class="pair"><section><h2>How I check a rebuild</h2><p>Changing the way a reader moves through a timeline can strand an old bookmark. I compare the new page with the old one, check the photographs and credits, test the links to individual years and check the layout on a narrow screen.</p>
     <p>When the design changes, a researcher’s link to a year should still take them there.</p></section>
     <section><h2>Learn the method</h2><p>Bring a public dataset or a report. I can teach you to trace a claim, build a small interactive view and write a check that catches missing records on the next update.</p>
     <p><a href="/ai-tutoring/gemini/">Practice comparing sources in Gemini</a> · <a href="/consulting/#policy">Explore policy research and program design</a></p></section></div>
     <p>This is an independent public-records project. It does not speak for a college, commission or government agency.</p>""")

page(systems,'AI Systems, Automation and Policy Consulting in Reno | Jarret Orcutt',
     'Learn to build automated systems, plan operational handoffs and test AI tools with Jarret Orcutt in Reno. Explore independent consulting and policy research.',
     'Reno, Nevada · Independent teaching and consulting','Bring me the whole problem',
     """<p>What would stop working if your most experienced person took a month off? Show me the steps they handle. I can teach you to document them, build the parts worth automating and test whether someone else can run the system.</p>
     <div class="btns"><a class="btn hot" href="#start">Discuss a project</a><a class="btn" href="#systems">See what we can build</a></div>""",
     """<section id="systems"><h2>From intake to handoff</h2>
     <p>Suppose requests come in by email, two people copy them into different spreadsheets and one person knows which requests need a call. Buying another tool won’t settle who owns the next step.</p>
     <div class="topics"><a href="/ai-tutoring/workflow-automation/"><strong>Process automation →</strong><span>Map the intake fields, remove duplicate entry and route exceptions to a person. Try a reporting exercise.</span></a>
     <a href="/ai-tutoring/custom-gpts/"><strong>Knowledge and continuity →</strong><span>Turn approved procedures into a searchable guide. Test what it does when a rule is missing.</span></a>
     <a href="/ai-tutoring/claude-code/"><strong>Build and maintain the system →</strong><span>Connect a form, data store and dashboard. Use version control to track changes and recover a working version.</span></a></div></section>
     <section class="tint"><div class="label">A practical test for scaling</div><h2>Double the requests. Change the operator.</h2>
     <p>Give a second person the written instructions and a batch of fictional requests. Include a duplicate, a missing field and a failed notification. Can they spot the errors, restart safely and explain what still needs attention?</p>
     <p>We can measure time per request, corrections and unresolved cases before expanding the system. A useful handoff includes a process map, a working example, test cases and a recovery checklist.</p>
     <a href="/ai-tutoring/codex-antigravity-github/">See how I divide a software build among AI agents</a></section>
     <div class="pair"><section id="policy"><h2>Policy and program design</h2>
     <p>I work at the intersection of reentry, education and workforce development. I can teach you to compare public sources, map how a policy becomes a program and identify where someone could fall through a handoff.</p>
     <p>For example, if a program promises a referral, what record shows that the person actually reached the next service? We can work through the evidence needed to answer that question.</p>
     <p><a href="/projects/nevada-prison-record/">Explore Nevada Prison Record</a> · <a href="/talks/">Watch my public presentations</a></p></section>
     <section id="start"><h2>What would you like to change?</h2><p>Tell me what you’re trying to accomplish, who does the work today and where it breaks down. A short description is enough. Keep client records, student information and internal documents out of the first message.</p>
     <p><a class="btn hot" href="https://www.linkedin.com/in/jarret-orcutt/">Contact Jarret on LinkedIn ↗</a></p>
     <p>My independent consulting is separate from TMCC and my public service. I don’t offer access to officials or influence over public decisions.</p></section></div>""")


# Include only published portfolio directories. Project sites maintain their own maps.
namespace='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',namespace)
root=ET.Element('urlset',xmlns=namespace)
for route in ['', 'about/', 'projects/', 'talks/', 'cv/',hub,detail,job,demo,private,systems,record,*guide_routes]:
    assert Path(route+'index.html').exists()
    ET.SubElement(ET.SubElement(root,'url'),'loc').text=base+route
ET.indent(root)
ET.ElementTree(root).write('sitemap.xml',encoding='utf-8',xml_declaration=True)
