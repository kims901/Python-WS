from dotenv import load_dotenv
from src.workflow import Workflow

load_dotenv()


def main():
    workflow = Workflow()
    while True:
        query = input("Enter a developer tools comparison query (or 'exit' to quit): ")
        if query.lower() == "exit":
            break

        final_state = workflow.run(query)

        print("-" * 40)

        for i, company in enumerate(final_state.companies, start=1):
            print(f"Company {i}: {company.name}")
            print(f"Website: {company.website}")
            print(f"Pricing Model: {company.pricing_model}")
            print(f"Open Source: {company.is_open_source}")
            print(f"Description: {company.description}")

            if company.tech_stack:
                print(f"Tech Stack: {', '.join(company.tech_stack)}")

            if company.language_support:
                print(f"Language Support: {', '.join(company.language_support)}")

            if company.api_available is not None:
                print(f"API Available: {company.api_available}")

            if company.integration_capabilities:
                print(
                    f"Integration Capabilities: {', '.join(company.integration_capabilities)}"
                )

        print("\nFinal Recommendation:")

        if final_state.analysis:
            print(final_state.analysis)
        else:
            print("No recommendation generated.")


if __name__ == "__main__":
    main()
