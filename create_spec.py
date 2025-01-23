import json
from jinja2 import Template

def generate_markdown(template_path, json_path):
    """
    Generates a Markdown file using a Jinja template and a JSON file.

    :param template_path: Path to the Jinja template file (.jinja or .txt)
    :param json_path: Path to the JSON file containing the data
    :param output_path: Path where the output Markdown file will be saved
    """

    # Load Jinja template from file
    with open(template_path, "r", encoding="utf-8") as template_file:
        template_content = template_file.read()
    
    # Load JSON data from file
    with open(json_path, "r", encoding="utf-8") as json_file:
        data = json.load(json_file)

    # Render template with JSON data
    template = Template(template_content)
    markdown_output = template.render(data)

    output_path = json_path.replace(".json", ".md")

    # Save the rendered Markdown to a file
    with open(output_path, "w", encoding="utf-8") as output_file:
        output_file.write(markdown_output)

    print(f"Markdown file generated: {output_path}")

# Example usage
if __name__ == "__main__":
    template_path = "scripts/spec_template_scene.jinja"  # Path to your Jinja template
    json_path = "scripts/spec_content_scene1_updated.json"         # Path to your JSON data file

    generate_markdown(template_path, json_path)
