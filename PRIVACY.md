# Privacy

This plugin sends requests only to ArabyBot, at `https://app.arabybot.com` and `https://arabybot.com`.

- What it sends: your send key (as a Bearer header) and the values of each tool call. For a message
  that is the recipient's phone number, the template or the text, and your reference. ArabyBot passes
  the message to Meta's WhatsApp Business API, which delivers it.
- Check Phone Number sends only the number and the country you typed, without your key.
- What comes back: the id and state of your messages, your own templates, or the details of the number.
- The plugin itself does not collect, store or log any user data. Dify stores the key as an encrypted
  credential.
- ArabyBot keeps your messages in your account under its privacy policy: https://arabybot.com/privacy

Contact: support@arabybot.com
