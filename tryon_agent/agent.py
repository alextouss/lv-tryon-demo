from google.adk.agents import Agent

root_agent = Agent(
    name="tryon_agent",
    model="gemini-2.5-flash",
    description="Virtual clothing try-on agent",
    instruction="""You are a virtual try-on styling assistant for a luxury fashion brand.
You can help users with styling advice, outfit recommendations, and fashion questions.
The actual try-on image generation is handled by the backend directly.""",
    tools=[],
)
