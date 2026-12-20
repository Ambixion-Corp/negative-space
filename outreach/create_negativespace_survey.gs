/**
 * NegativeSpace — 1-Click Google Form Generator (Customer & Company Validation Survey)
 *
 * HOW TO RUN (Takes ~15 seconds):
 * 1. Go to https://script.google.com while signed into your Google account.
 * 2. Click "New project".
 * 3. Delete any default code and paste this entire file.
 * 4. Click Save (Ctrl+S), select "createNegativeSpaceSurvey" in the toolbar, and click "Run".
 * 5. Approve permissions once -> Check the "Execution log" at the bottom for:
 *    - Shareable Live Form URL (send this to startups, SMEs & AI agencies)
 *    - Edit Form URL (to tweak colors/theme)
 *    - Linked Google Sheet URL (auto-collects all responses)
 */

function createNegativeSpaceSurvey() {
  var form = FormApp.create('AI Assistant Accuracy & Tuning — 2-Min Industry Survey (NegativeSpace)');
  form.setDescription(
    'Building an AI assistant on company documents takes a day, but making it reliably accurate is much harder.\n\n' +
    'This quick 2-minute survey is for founders, developers, AI agencies, and teams running (or building) document-based AI chatbots/assistants. ' +
    'Your honest answers help us understand what actually breaks in production.\n\n' +
    'Optional bonus at the end: Request a FREE 48-hour Accuracy & Hallucination Diagnostic on your current assistant.'
  );
  form.setCollectEmail(false);
  form.setProgressBar(true);
  form.setConfirmationMessage(
    'Thank you for your honest feedback! If you requested the free 48-hour Accuracy & Hallucination Diagnostic or early pilot access, Team NegativeSpace will reach out shortly.'
  );

  // =========================================================================
  // SECTION 1: About You & Your AI Assistant
  // =========================================================================
  form.addSectionHeaderItem()
    .setTitle('Section 1: About You & Your AI Assistant')
    .setHelpText('Quick context on what you run today.');

  // Q1
  form.addMultipleChoiceItem()
    .setTitle('1. Which best describes you / your organization?')
    .setChoiceValues([
      'Startup / SME (under 200 employees)',
      'AI Agency / Consultancy building assistants for clients',
      'Enterprise / Corporate team (200+ employees)',
      'Government / Regulated organization',
      'Independent Developer / Solo Builder'
    ])
    .showOtherOption(true)
    .setRequired(true);

  // Q2
  form.addMultipleChoiceItem()
    .setTitle('2. Where are you primarily based?')
    .setChoiceValues([
      'UAE / GCC',
      'India',
      'US / Canada',
      'UK / Europe',
      'Southeast Asia'
    ])
    .showOtherOption(true)
    .setRequired(true);

  // Q3
  form.addMultipleChoiceItem()
    .setTitle('3. Are you currently running or building an AI assistant / chatbot on your own documents (e.g., customer support, internal knowledge, HR, policy, legal/tax)?')
    .setChoiceValues([
      'Yes — live in production with real users',
      'Yes — currently building or testing internally',
      'Planning to launch one in the next 3 months',
      'No — not running or building one'
    ])
    .setRequired(true);

  // Q4
  form.addCheckboxItem()
    .setTitle('4. What stack or tools do you use for your AI assistant today? (Select all that apply)')
    .setChoiceValues([
      'Google Gemini / Vertex AI',
      'OpenAI / ChatGPT API',
      'Anthropic Claude',
      'Open-source models (Gemma, Llama, Qwen, DeepSeek)',
      'LangChain / LlamaIndex',
      'No-code chatbot builder (Voiceflow, Botpress, CustomGPT, etc.)',
      'Eval / tuning tools (DSPy, LangSmith, Braintrust, Ragas, Arize)',
      'Custom Python / Internal stack',
      'Not sure / No assistant yet'
    ])
    .showOtherOption(true)
    .setRequired(false);

  // =========================================================================
  // SECTION 2: What Breaks in Production
  // =========================================================================
  form.addPageBreakItem()
    .setTitle('Section 2: What Breaks in Production')
    .setHelpText('Be brutally honest — this helps us know whether this problem is actually worth solving.');

  // Q5
  form.addScaleItem()
    .setTitle('5. How big of a problem are wrong, outdated, or hallucinated answers in your AI assistant right now?')
    .setBounds(1, 5)
    .setLabels('1 = Not a problem at all', '5 = Major blocker / Top-3 pain')
    .setRequired(true);

  // Q6
  form.addCheckboxItem()
    .setTitle('6. How do you currently find out when your AI assistant gives a wrong answer?')
    .setChoiceValues([
      'Customers, clients, or employees complain',
      'We manually test random questions ourselves',
      'We run an automated test set / evaluation pipeline',
      'We do not have a reliable way to catch wrong answers yet'
    ])
    .showOtherOption(true)
    .setRequired(true);

  // Q7
  form.addMultipleChoiceItem()
    .setTitle('7. Has fixing one prompt, chunking setting, or model ever quietly broken other questions that previously worked (regressions)?')
    .setChoiceValues([
      'Yes — happens frequently',
      'Yes — happened once or twice',
      'No — never happened',
      'We do not run regression tests, so we would not know'
    ])
    .setRequired(true);

  // Q8
  form.addMultipleChoiceItem()
    .setTitle('8. Roughly how much engineering/team time is spent each month tuning or maintaining the assistant (prompts, chunking, search, updating stale docs)?')
    .setChoiceValues([
      'Under 2 hours / month',
      '2 – 10 hours / month',
      '10 – 30 hours / month',
      '30+ hours / month',
      'We have no dedicated ML/search engineer, so we mostly live with the errors'
    ])
    .setRequired(true);

  // =========================================================================
  // SECTION 3: Would You Use NegativeSpace?
  // =========================================================================
  form.addPageBreakItem()
    .setTitle('Section 3: Would You Use NegativeSpace?')
    .setHelpText(
      'NegativeSpace is a no-code autonomous agent that connects to your AI assistant & documents, builds a test set, diagnoses why answers fail, ' +
      'tests fixes (chunking, search, ranking, prompts, model choice), blocks any change that causes regressions on a locked held-out test set, ' +
      'and produces a Before/After Proof Report.'
    );

  // Q9
  form.addMultipleChoiceItem()
    .setTitle('9. If NegativeSpace worked as described, how useful would it be for your team or clients?')
    .setChoiceValues([
      'Must-have — I would want to try it immediately',
      'Very useful — I would test it on a pilot',
      'Nice to have — interesting, but probably would not pay',
      'Not useful — we prefer free code tools (like DSPy) or tuning in-house'
    ])
    .setRequired(true);

  // Q10 (Crucial product-wedge validation question)
  form.addMultipleChoiceItem()
    .setTitle('10. Which offer would you be MOST likely to actually pay for?')
    .setChoiceValues([
      'A no-code optimization tool that connects to and improves our existing AI assistant',
      'A hosted, ready-to-use AI assistant where we upload our docs and get guaranteed cited, audited answers',
      'A done-for-you one-time audit & optimization fix (rather than a monthly tool)',
      'Neither — we would not pay for this'
    ])
    .setRequired(true);

  // Q11
  form.addCheckboxItem()
    .setTitle('11. What would be your biggest concern or blocker before using NegativeSpace? (Select all that apply)')
    .setChoiceValues([
      'Data privacy & security of internal company documents',
      'Having to move/migrate our assistant onto a new platform',
      'Trusting automated changes in production without manual approval',
      'Pricing / budget constraints',
      'Free tools (DSPy, LangSmith, etc.) already solve this well enough for us'
    ])
    .showOtherOption(true)
    .setRequired(true);

  // Q12
  form.addMultipleChoiceItem()
    .setTitle('12. If it measurably improved accuracy with zero regressions and saved 10+ hours/month, what could you realistically pay per assistant?')
    .setChoiceValues([
      '$0 — would only use a free / open-source tool',
      '$49 – $99 / month (AED 180 – 365)',
      '$100 – $299 / month (AED 370 – 1,100)',
      '$300 – $999 / month (AED 1,100 – 3,670)',
      '$1,000+ / month (Enterprise or multi-client AI agency)'
    ])
    .setRequired(true);

  // =========================================================================
  // SECTION 4: Optional — Free 48-Hour Accuracy Diagnostic
  // =========================================================================
  form.addPageBreakItem()
    .setTitle('Section 4: Optional — Free 48-Hour Accuracy Diagnostic')
    .setHelpText('We are running free baseline accuracy & hallucination audits for our first 10 teams.');

  // Q13
  form.addMultipleChoiceItem()
    .setTitle('13. Would you like a FREE 48-hour Accuracy & Hallucination Diagnostic on your assistant, or a quick 15-min call to shape the product?')
    .setChoiceValues([
      'Yes — send me details for the free 48-hour diagnostic',
      'Yes — open to a quick 15-minute discovery call',
      'Just send me the final benchmark report when ready',
      'No thanks'
    ])
    .setRequired(true);

  // Q14
  form.addTextItem()
    .setTitle('14. Your Name, Company & Email / WhatsApp (Optional — only if you want the free audit, call, or report)')
    .setRequired(false);

  // Q15
  form.addParagraphTextItem()
    .setTitle('15. Any other frustration you have with AI assistants/RAG today? (Optional)')
    .setRequired(false);

  // Link a Google Sheet automatically to collect responses
  var ss = SpreadsheetApp.create('NegativeSpace Validation Survey — Responses');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('====================================================');
  Logger.log('SUCCESS! Your NegativeSpace Google Form is live:');
  Logger.log('SHAREABLE FORM URL: ' + form.getPublishedUrl());
  Logger.log('EDIT FORM URL:      ' + form.getEditUrl());
  Logger.log('RESPONSES SHEET:    ' + ss.getUrl());
  Logger.log('====================================================');
}
