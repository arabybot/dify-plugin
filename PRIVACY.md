# Privacy

This plugin transmits personal data: the phone number of the person you write to, and the message.
It sends requests only to ArabyBot, at `https://app.arabybot.com` and `https://arabybot.com`.

## What is sent, and why

- Send Template and Send Text: the recipient's phone number, the template or the text, its values, and
  your reference. They are needed to deliver the message.
- Message Status and List Templates: the id of a message, or nothing but your key.
- Check Phone Number: the number and the country you typed, to validate and format it. No key is sent.
- Your send key travels as a Bearer header with every call except Check Phone Number.

## Where it goes

- ArabyBot keeps your messages in your account and passes each one on for delivery:
  https://arabybot.com/privacy
- Meta delivers the message through the WhatsApp Business API: https://www.whatsapp.com/legal/privacy-policy

## What the plugin keeps

The plugin itself does not store or log any user data, and it has no analytics. Dify stores the key as
an encrypted credential.

Contact: support@arabybot.com
