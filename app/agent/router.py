from dataclasses import dataclass
import dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from pydantic_graph import End, GraphBuilder

from app.pipeline import chuker, indexer, retiever  # verify: retriever

dotenv.load_dotenv()


@dataclass
class RouterState:
    user_input: str
    result: str = ""


@dataclass
class RouterDeps:
    # Agar pipeline ko extra clients/DB chahiye to yahan rakhein
    source: str = "cli"


class RouterOutput(BaseModel):
    result: str = Field(..., description="The result of the routing process.")


main_router = Agent(
    "openai:gpt-4o-mini",
    deps_type=RouterDeps,
    output_type=RouterOutput,
    retries=3,
    instructions=(
        "Route the user input to the appropriate pipeline tool: "
        "chunk -> run_chunker, index -> run_indexer, retrieve -> run_retriever. "
        "If none match, return a clear message in result."
    ),
)


@main_router.tool
def run_chunker(ctx: RunContext[RouterDeps], text: str) -> str:
    """Chunk the input text."""
    return str(chuker.process(text))


@main_router.tool
def run_indexer(ctx: RunContext[RouterDeps], text: str) -> str:
    """Index the input text."""
    return str(indexer.process(text))


@main_router.tool
def run_retriever(ctx: RunContext[RouterDeps], query: str) -> str:
    """Retrieve relevant data for the query."""
    return str(retiever.retrieve(query))


builder = GraphBuilder(
    state_type=RouterState,
    deps_type=RouterDeps,
    output_type=RouterOutput,
)

# 1. Agent node add karein (user_input ko prompt banakar run karega)
router_node = builder.add_node(
    main_router,
    # Apne installed pydantic-graph version ke hisaab se prompt/input mapping check karein
)

# 2. Entry se router_node, aur router_node se End (self-loop nahi)
builder.add_edge(builder.start_node, router_node)
builder.add_edge(router_node, End)

graph = builder.build()