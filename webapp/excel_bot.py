import pandas as pd
import plotly.express as px
import plotly.io as pio
import os
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

user_message = "Creat pie charts with 'Category' "

def answer_excel_question(user_message, excel_file_path):
    try:
        # Read Excel
        sheets_dict = pd.read_excel(excel_file_path, engine="openpyxl", sheet_name=None)
        df = sheets_dict['Sheet1']
        df_preview = df.head(20)
        df_string = df_preview.to_markdown(index=False)

        # Column info to guide LLM
        col_info = ", ".join(df.columns)

        # LLM setup
        model = OllamaLLM(model="llama3")
        template = """
        You are an expert in Microsoft Excel and data visualization.
        If the user asks for a chart, respond with the exact Python code using Plotly to generate it from the given data.
        Use the following columns: {columns}
        Otherwise, answer the question based on the data.
        Respond with only the answer or code—no explanations or extra text.

        question: {question}
        Excel Data:
        {df}
        """
        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | model

        # Get LLM response
        result = chain.invoke({
            "question": user_message,
            "df": df_string,
            "columns": col_info
        })

        # Look for Plotly chart code
        if "px." in result and "fig" in result:
            code_lines = [line for line in result.split('\n') if not line.strip().startswith("```")]
            chart_code = "\n".join(code_lines)

            # Run in sandboxed environment
            local_env = {"df": df.head(100), "px": px, "pio": pio}
            exec(chart_code, {}, local_env)

            fig = local_env.get("fig")
            if fig:
                os.makedirs("charts", exist_ok=True)
                chart_path = "charts/generated_chart.png"
                fig.write_image("chart_path")
                return chart_path
            else:
                return "LLM response didn't create a valid Plotly figure (fig)."

        return result

    except Exception as e:
        print(f"Error: {str(e)}")
