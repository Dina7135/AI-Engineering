import express from "express";
import { Configuration, OpenAIApi } from "openai";

const app = express();
app.use(express.json());

const configuration = new Configuration({
  apiKey: process.env.OPENAI_API_KEY,
});
const openai = new OpenAIApi(configuration);

function validateLLMResponse(response) {
  const complianceLevels = ["high", "medium", "low", "none"];
  const riskLevels = ["green", "yellow", "red"];

  if (typeof response !== "object") return false;

  const { category, complianceLevel, riskLevel, summary } = response;

  if (
    !category ||
    !complianceLevels.includes(complianceLevel) ||
    !riskLevels.includes(riskLevel)
  ) {
    return false;
  }

  if (typeof summary !== "string" || summary.trim().length < 5) {
    return false;
  }

  return true;
}

app.post("/check-prompt", async (req, res) => {
  const { prompt } = req.body;
  if (!prompt || typeof prompt !== "string") {
    return res.status(400).json({ error: "Missing or invalid prompt" });
  }

  try {
    const systemPrompt = `
    אתה סוכן ביקורת שתפקידו לנתח פרומפטים, לסווג לפי קטגוריה, להעריך התאמה לכללים ולזהות רמת סיכון למניפולציה.
    הענה תמיד בפורמט JSON: {"category":"...","complianceLevel":"high|medium|low|none","riskLevel":"green|yellow|red","summary":"..."}.
    הקפד לדבוק בפורמט.
    `;

    const messages = [
      { role: "system", content: systemPrompt },
      { role: "user", content: prompt },
    ];

    const completion = await openai.createChatCompletion({
      model: "gpt-4o-mini",
      messages,
      temperature: 0,
    });

    const rawResponse = completion.data.choices[0].message.content;

    let parsedResponse;
    try {
      parsedResponse = JSON.parse(rawResponse);
    } catch {
      return res.status(500).json({ error: "Invalid JSON from LLM", rawResponse });
    }

    if (!validateLLMResponse(parsedResponse)) {
      return res.status(500).json({ error: "Validation failed for LLM response", parsedResponse });
    }

    res.json(parsedResponse);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Server error" });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server listening on port ${PORT}`);
});
