
import os
from google.cloud import discoveryengine_v1 as discoveryengine

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "global"  # Use "global" for Data Stores
DATA_STORE_ID = "vca-tax-legal-datastore"

def main():
    """Main function to run the interactive chat with Vertex AI Search."""
    
    # 1. Initialize the Search Service Client
    # This uses Application Default Credentials (ADC) for authentication.
    client = discoveryengine.SearchServiceClient()

    # 2. Construct the full path for the serving configuration
    serving_config = client.serving_config_path(
        project=PROJECT_ID,
        location=LOCATION,
        data_store=DATA_STORE_ID,
        serving_config="default_search",
    )
    
    print("--- Vertex AI Search Chat ---")
    print(f"Project: {PROJECT_ID}")
    print(f"Data Store: {DATA_STORE_ID}")
    print("-----------------------------")

    # 3. Start an interactive chat loop
    while True:
        user_question = input("\nEnter your question (or 'exit' to quit): ")
        if user_question.lower() == 'exit':
            print("Exiting chat. Goodbye!")
            break

        # 4a. Create a SearchRequest
        request = discoveryengine.SearchRequest(
            serving_config=serving_config,
            query=user_question,
            page_size=5,  # Number of search results to base the summary on
            # 4b. Enable summary generation
            content_search_spec=discoveryengine.SearchRequest.ContentSearchSpec(
                summary_spec=discoveryengine.SearchRequest.ContentSearchSpec.SummarySpec(
                    summary_result_count=5,
                    include_citations=True,
                    ignore_adversarial_query=True,
                ),
                snippet_spec=discoveryengine.SearchRequest.ContentSearchSpec.SnippetSpec(
                    return_snippet=True
                )
            ),
            # Optional: Enable some nice-to-have features
            query_expansion_spec=discoveryengine.SearchRequest.QueryExpansionSpec(
                condition=discoveryengine.SearchRequest.QueryExpansionSpec.Condition.AUTO,
            ),
            spell_correction_spec=discoveryengine.SearchRequest.SpellCorrectionSpec(
                mode=discoveryengine.SearchRequest.SpellCorrectionSpec.Mode.AUTO
            ),
        )

        try:
            response = client.search(request)
            
            # 4c. Print the AI's summary text (the answer)
            summary = response.summary.summary_text
            print("\n--- Answer ---")
            print(summary)

            # 4d. Print the list of sources used
            print("\n--- Sources ---")
            sources = []
            for result in response.results:
                # The 'link' field in derived_struct_data holds the GCS URI
                link = result.document.derived_struct_data.get('link', 'Unknown Link')
                # Extract just the filename from the GCS URI
                filename = os.path.basename(link)
                if filename not in sources:
                    sources.append(filename)
            
            if sources:
                for source in sources:
                    print(f"  - {source}")
            else:
                print("  - No sources cited in the summary.")
            print("---------------")

        except Exception as e:
            print(f"\nAn error occurred while searching: {e}")


if __name__ == "__main__":
    main()
