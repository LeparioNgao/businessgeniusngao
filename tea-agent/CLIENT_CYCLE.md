# Kericho Tea Estate Agent — Client Cycle

## Stage 1: Brief Analysis

**Problem:** Estate staff need a quick harvest decision based on current weather, but manually checking several forecast values may delay action.

**Deliverable:** A Python AI agent that obtains Kericho weather information, applies the agreed harvest rules, and provides a plain-language recommendation.

**Success criteria:** Weather tool use is limited to weather-dependent questions, live and simulated modes work, tool errors fail safely, and the recommendation follows the agreed thresholds.

**Reasonable assumptions:**
- The first version covers Kericho only.
- The agent uses OpenWeather and Anthropic API credentials supplied by the estate.
- Weather remains a planning aid; estate supervisors make the final field decision.
- The agreed thresholds are not agronomic guarantees.

## Stage 2: Clarifying Question

> Should the recommendation use the estate's local forecast station if one is available, or should the first version use one OpenWeather location for Kericho town and surrounding estate coordinates?

Assuming no reply, the first version will use the agreed Kericho location and document that boundary.

## Stage 3: Proposal

Hello,

You need a faster way to decide whether weather conditions support tea harvesting in Kericho. I will build a Python agent that calls an approved weather API when required, applies the agreed rain, temperature, and humidity conditions, and returns a clear recommendation in plain language.

**Deliverables:** Live agent, interactive question mode, simulated offline mode, mocked tests, setup instructions, and a short operator guide.

**Fee and timeline:** KES 20,000, delivery within 5 working days after API access and location confirmation. Payment: 50% deposit and 50% after delivery confirmation.

This version provides a planning recommendation only and does not replace an on-site supervisor's judgement. Shall I proceed?

## Stage 4: Scope

**Included:** One-location Kericho weather lookup, Claude function-calling logic, agreed harvest thresholds, live and offline modes, automated tests, and README instructions.

**Not included:** Multiple estates or fields, historic forecasts, agronomic modelling, sensor integration, field automation, SMS alerts, or an operations dashboard.

**Client provides:** Anthropic and weather API credentials, confirmed location coordinates, and approval of the harvest thresholds.

## Stage 5: Build and Validation

- Added weather function calling.
- Connected weather results to the plain-language recommendation.
- Added fake weather and Anthropic responses for offline testing.
- Tested normal and error paths without live API usage.

## Stage 6: Delivery Message

Hello,

The Kericho Tea Estate Agent is ready for acceptance review. It retrieves weather conditions, applies the agreed harvest thresholds, and explains whether conditions are suitable, cautious, or unsuitable.

Please test a live example and the provided offline mode. The delivery folder contains setup, usage, test, and limitations instructions. Please confirm when the output is acceptable for operational planning.

## Stage 7: Revision Response

SMS alerts or dashboard monitoring would be new features outside the original scope. I can provide a separate quote after confirming recipients, alert timing, reporting fields, and hosting requirements.
