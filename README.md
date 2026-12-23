# ArabyBot WhatsApp for Dify

Give a Dify agent or workflow a WhatsApp number. The messages leave from your own
business number over the official WhatsApp Business API, through
[ArabyBot](https://arabybot.com), a messaging platform from Cairo that is a Meta
Business Partner.

Source: https://github.com/arabybot/dify-plugin

## Tools

| Tool | What it does |
| --- | --- |
| Send Template | Sends an approved WhatsApp template to one person. Use it to start a conversation. |
| Send Text | Sends a free text to a person who wrote to you in the last 24 hours. |
| Message Status | Tells you whether a message was delivered, read or failed, and why. Read-only. |
| List Templates | Lists your templates with their language, status and body. Read-only. |
| Check Phone Number | Validates and formats a number from 22 Arab countries and names its network. Free, read-only, and no key is sent. |

## Setup

1. Open an account at [arabybot.com](https://arabybot.com) on a plan that has Developer tools,
   and connect your WhatsApp number.
2. In the dashboard, open Developer tools and create a send key. It starts with `abk_`.
3. In Dify, install this plugin, open it under Tools and paste the key.

Dify checks the key by reading its own details. No message is sent.

## Usage

Add the tools to an agent, a chatflow or a workflow. For example:

- An order workflow sends the `order_shipped` template with `["Mona", "1042"]` as its variables
  and `order-1042-shipped` as its reference.
- An agent is asked "Did the message to Mona arrive?" and reads Message Status.
- A form step cleans the number a customer typed with Check Phone Number before anything is sent.

Two rules come from WhatsApp itself:

- A business may start a conversation only with a template that Meta approved.
- A free text is delivered only within 24 hours of the person's last message.

Set a reference on every message that matters. ArabyBot never sends the same reference twice, so
a workflow that runs again does not write to the person again. If WhatsApp does not confirm a
message, the tool says so and gives you its id to check instead of sending it a second time.

Send only to people who agreed to hear from you. Meta sets a price for each template message.

## Connection requirements

- Outbound HTTPS to `app.arabybot.com` for sending, and to `arabybot.com` for the number check.
- An ArabyBot send key, the API key of your account. Up to 600 calls a minute for each key. Delete it in
  the dashboard at any time.

## More

- [Send API reference](https://arabybot.com/guides/whatsapp-send-api-reference?lang=en): every field and error code
- [Arab phone number API](https://arabybot.com/phone-api?lang=en)
- [Developer page](https://arabybot.com/developers?lang=en): the libraries for Node.js, PHP, Python and Go

## Privacy

See [PRIVACY.md](PRIVACY.md). Questions: support@arabybot.com
