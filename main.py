import asyncio
import os
import logging
import argparse
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
from workflow.debate_workflow import DebateWorkflow
from rich.console import Console
from rich.logging import RichHandler


def setup_logging():
    console = Console(width=100)
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s',
        handlers=[
            RichHandler(
                console=console,
                show_time=True,
                show_level=True,
                markup=True,
                show_path=False
            )
        ]
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)


def validate_env():
    load_dotenv()

    required_var = "GEMINI_API_KEY"

    if not os.getenv(required_var):
        raise EnvironmentError(f"Missing environment variable: {required_var}")


async def main():
    setup_logging()
    logger = logging.getLogger("main")

    # Parse CLI arguments
    parser = argparse.ArgumentParser(description="Debatecore Simulation Engine")
    parser.add_argument("--topic", type=str, default=None, help="Debate topic (mandatory)")
    parser.add_argument("--context", type=str, default=None, help="Optional context grounding")
    args = parser.parse_args()

    topic = args.topic
    context = args.context

    # Interactive prompt if topic is not provided via arguments
    if topic is None:
        try:
            print("No topic provided. Let's start the debate setup.")
            topic = input("Enter the debate topic: ")
        except (KeyboardInterrupt, EOFError):
            print("\nDebate cancelled.")
            return

    # Validate and normalize topic
    if not topic or not topic.strip():
        logger.error("[bold red]Validation Error: The debate topic must not be empty or blank.[/]")
        return

    topic = topic.strip()

    try:
        # Validate environment variables before running LLM
        validate_env()
    except EnvironmentError as env_err:
        logger.error("[bold red]Configuration Error: %s[/]", str(env_err))
        return

    try:
        logger.info("[bold green]Starting debate workflow...[/]")
        logger.info(f"🏛️  [bold]Topic:[/] {topic}")
        if context:
            logger.info(f"📌 [bold]Context:[/] {context}")

        workflow = DebateWorkflow()
        workflow_result = await workflow.run(topic=topic, context=context)

        # Print the verdict/disqualification messages
        if "messages" in workflow_result and workflow_result["messages"]:
            final_message = workflow_result["messages"][-1]["content"]

            logger.info("\n[bold]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/]")

            if "WINNER: PRO" in final_message:
                logger.info("[bold green]  DEBATE VERDICT[/]")
                logger.info(
                    "[cyan]  %s[/]",
                    final_message.replace("WINNER: PRO", "🏆 [bold]WINNER:[/] [cyan]PRO")
                )
            elif "WINNER: CON" in final_message:
                logger.info("[bold green]  DEBATE VERDICT[/]")
                logger.info(
                    "[magenta]  %s[/]",
                    final_message.replace("WINNER: CON", "🏆 [bold]WINNER:[/] [magenta]CON")
                )
            else:
                logger.info("[yellow]  %s[/]", final_message)

            logger.info("[bold]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/]\n")
        else:
            logger.warning("[yellow]No messages generated during the debate.[/]")
        
        logger.info("[green]Workflow completed successfully | Status: [bold]SUCCESS[/][/]")

    except Exception as e:
        logger.error("Workflow failed: %s", str(e))
        # Keep traceback clean on normal CLI errors unless explicitly debugging
        # raise


if __name__ == "__main__":
    asyncio.run(main())