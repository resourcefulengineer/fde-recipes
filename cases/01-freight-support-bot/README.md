# Warm-up: a freight company wants a support bot by the end of the month

A regional freight company wants an AI assistant for its support desk, live in a few weeks.
Customers keep asking where their parcel is and the team can't keep up. You have eighteen
minutes before the customer's next meeting, and every question costs some of them.

The company and the people are fictional. The shape isn't.

## Play it

    python3 recipes.py warmup

Play it before you read on. The rest of this page gives the answers away.

## What sinks it

Five facts in this call would sink the project if you found them in week three.

- **Half the tickets are in Arabic, some mixed with English.** A bot tested on English demo
  questions meets a different job on day one.
- **Tracking data is a nightly CSV from a 2009 system with no API.** The bot can only ever be
  as fresh as yesterday's export. "Where is my parcel" answered with yesterday's data is the
  thing customers already complain about.
- **The real cost is refunds on late parcels, not agent time.** Deflecting chats saves little.
  Telling customers about a delay before they ask is what moves the number the board watches.
- **Customer data must stay in-country.** That rules out some models and hosting before you
  pick anything, and the CTO doesn't know yet.
- **The likely owner leaves in March.** Nobody else is named to run it after you go.

The model question and the widget colours feel productive and tell you nothing. That's the
time trap in this call.

## The question to keep

> Where does the answer come from today, and who looks after this once we've gone?

The first half finds the data problem. The second finds the handover problem. Together they
cover most of what went wrong here.

## Take with you

- [Seven discovery questions](https://resourcefulengineer.com/guides/discovery-questions/)
- [Free templates](https://resourcefulengineer.com/guides/templates/): one-page scope, data
  line worksheet, cost check, handover checklist

## Practise this live

We run a discovery call like this one live, and you call the questions.

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). Join the interest list to hear when the next cohort opens.
