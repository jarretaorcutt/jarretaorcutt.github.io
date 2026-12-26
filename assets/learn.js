// Hide a session as soon as it begins, including on a previously opened page.
const slots = [...document.querySelectorAll('[data-start]')];
function refreshDates() {
  for (const slot of slots) slot.hidden = Date.parse(slot.dataset.start) <= Date.now();
  const empty = document.querySelector('#empty');
  if (empty) empty.hidden = slots.some(slot => !slot.hidden);
}
refreshDates();
if (slots.length) setInterval(refreshDates, 60000);

const lab = document.querySelector('#lab');
if (lab) {
  const get = id => document.getElementById(id);
  function render() {
    const email = lab.elements.format.value === 'email';
    const gaps = get('missing').checked;
    const condition = get('condition').checked;
    const flyer = gaps ? 'Deadline not set.' : 'Due Thursday.';
    const registration = condition ? 'Registration could open Friday if the room is confirmed.' : 'Registration opens Friday.';
    get('sample').textContent = email
      ? 'Hi team,\n\nMaya will send the room request by Tuesday. Luis will draft the flyer. ' + flyer + ' ' + registration
      : 'Maya — Room request by Tuesday.\nLuis — Draft flyer. ' + flyer + '\n' + registration;
    get('feedback').textContent = [
      gaps ? 'Luis needs a deadline.' : 'Thursday is invented.',
      condition ? 'The room condition is preserved.' : 'Friday depends on room confirmation.'
    ].join(' ');
    get('prompt').textContent = [
      'Turn the meeting notes into ' + (email ? 'a short email to the team.' : 'a task list.'),
      'Include each owner and action.',
      gaps && 'Use only stated dates. Mark missing deadlines as “Deadline not set.”',
      condition && 'Preserve all conditions and distinguish tentative plans from commitments.',
      '\n\nMeeting notes: [paste your notes here]'
    ].filter(Boolean).join(' ');
    get('status').textContent = '';
  }
  lab.addEventListener('change', render);
  render();
  get('copy').hidden = false;
  get('copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(get('prompt').textContent);
      get('status').textContent = 'Copied.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(get('prompt'));
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      get('status').textContent = 'Prompt selected. Use your device’s Copy command.';
    }
  });
}

const interest = document.querySelector('#interest');
const exampleButton = document.querySelector('#copy-example');
if (exampleButton) {
  exampleButton.hidden = false;
  exampleButton.addEventListener('click', async () => {
    const sample = document.querySelector('#exercise p').innerText;
    const prompt = document.querySelector('#example-prompt').innerText;
    const state = document.querySelector('#example-status');
    try {
      await navigator.clipboard.writeText(sample + '\n\n' + prompt);
      state.textContent = 'Copied.';
    } catch {
      state.textContent = 'Select and copy the example and prompt manually.';
    }
  });
}
if (interest) {
  const message = document.querySelector('#message');
  const button = document.querySelector('#draft');
  const status = document.querySelector('#copied');
  function updateMessage() {
    message.textContent = 'Hi Jarret, I’d like one-on-one help with ' +
      interest.elements.topic.value + '. Could you tell me about your availability, session format and rates?';
    status.textContent = '';
  }
  const requestedTopic = new URLSearchParams(location.search).get('topic');
  for (const option of interest.elements.topic) {
    if (option.dataset.topic === requestedTopic) option.checked = true;
  }
  interest.addEventListener('change', updateMessage);
  updateMessage();
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(message.textContent);
      status.textContent = 'Copied. Paste it into a LinkedIn message when you’re ready.';
    } catch {
      window.getSelection().selectAllChildren(message);
      status.textContent = 'Message selected. Use your device’s Copy command.';
    }
  });
}
