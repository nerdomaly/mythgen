import google.generativeai as genai
import os
import argparse
import re
from dotenv import load_dotenv

# --- The Prompt Template We Created ---
PROMPT_TEMPLATE = """
Provide an exhaustive and in-depth analysis of the mythological creature "{creature_name}".

The response must be formatted as Markdown and must include the following sections in this exact order. For each section, provide a comprehensive and detailed overview, focusing on the most common version of the creature while also noting significant regional variations.

1.  **Alternate Names and Pronunciation**: List any alternate names, spellings, or epithets for the creature. If a common phonetic pronunciation is available, please provide it.
2.  **Origin**: Give a detailed account of the creature's mythological and cultural origins. Specify the region, culture, and any foundational texts or stories it first appeared in. Focus on the most prominent origin story while briefly mentioning significant regional variations.
3.  **Appearance**: Provide a highly detailed physical description based on traditional lore and artistic depictions. Note key features, symbolic markings, and any important variations in its appearance across different tellings.
4.  **Behavior and Traits**: Detail the creature's typical temperament, complex habits, and its full range of powers or supernatural abilities. Use bullet points to list key traits for clarity. Provide a thorough explanation of its relationship with and disposition towards humans, gods, and other mythological beings.
5.  **Weaknesses**: Enumerate and explain any known vulnerabilities, aversions, or specific methods used to ward off, trap, or defeat the creature according to its folklore. If no specific weaknesses are commonly documented, state this clearly.
6.  **Interpretations**: Conduct a deep dive into the symbolic meaning of the creature. Discuss what it represented within its culture (e.g., a specific moral lesson, a societal fear, the personification of a natural phenomenon, a guardian, etc.).
7.  **Modern Culture**: List and describe notable examples of the creature's appearance and influence in modern popular culture, including literature, film, television, and video games.
8.  **Reference Links**: Provide 3-5 high-quality reference links for further reading. **Prioritize** links to academic papers, folkloric archives, or digitized primary source materials. Encyclopedic and other reliable web links are acceptable if the preferred sources are unavailable.
"""

def sanitize_filename(name):
    """Takes a string and returns a safe version for a filename."""
    name = name.replace(" ", "_")
    name = re.sub(r'[^\w-]', '', name)
    return name

def main():
    """Main function to run the script."""
    load_dotenv()
    
    # --- NEW: Define the output directory ---
    OUTPUT_DIR = "output"

    parser = argparse.ArgumentParser(description="Generate a markdown file about a mythological creature.")
    parser.add_argument("creature", type=str, help="The name of the mythological creature.")
    args = parser.parse_args()
    creature_name = args.creature

    print(f"🐉 Generating report for: {creature_name}...")

    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("❌ ERROR: GOOGLE_API_KEY not found.")
            print("Please create a .env file with your GOOGLE_API_KEY.")
            return

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-pro')
        formatted_prompt = PROMPT_TEMPLATE.format(creature_name=creature_name)

        print("Running Prompt:")
        print(formatted_prompt)

        response = model.generate_content(
                formatted_prompt, 
                request_options={"timeout": 120}
        )

        print("Response:")
        print(response)

        # --- NEW: Create the output directory if it doesn't exist ---
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        filename = sanitize_filename(creature_name) + ".md"
        
        # --- NEW: Create the full path for the output file ---
        output_path = os.path.join(OUTPUT_DIR, filename)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(response.text)
        
        print(f"✅ Success! Report saved as: {output_path}")

    except Exception as e:
        print(f"❌ An error occurred: {e}")

if __name__ == "__main__":
    main()
