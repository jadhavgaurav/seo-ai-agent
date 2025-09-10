# tasks.py

import os
import openai
from .celery_config import celery_app
from .services import serp_service, scraper_service
from . import crud, schemas
from .database import SessionLocal

# --- LangChain Imports ---
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

@celery_app.task(bind=True)
def generate_outline_task(self, project_id: int, keyword: str):
    """
    The main Celery task to generate a content outline using LangChain.
    """
    db = SessionLocal()
    try:
        # 1. Update project status (Unchanged)
        crud.update_project_status(db, project_id=project_id, status=schemas.ProjectStatus.IN_PROGRESS)

        # 2. Acquire data (Unchanged)
        print(f"Fetching SERP data for keyword: {keyword}")
        serp_data = serp_service.get_serp_results(keyword)
        if "error" in serp_data or "organic" not in serp_data:
            raise ValueError("Failed to fetch SERP data.")

        competitor_content = ""
        urls = [result['link'] for result in serp_data['organic'][:5]]
        for url in urls:
            print(f"Scraping content from: {url}")
            content = scraper_service.scrape_url_content(url)
            if content:
                competitor_content += f"--- CONTENT FROM {url} ---\n{content}\n\n"
        if not competitor_content:
            raise ValueError("Failed to scrape any competitor content.")

        # 3. Generate Outline with AI (Refactored with LangChain)
        print("Sending data to AI via LangChain for outline generation...")

        # --- a. Define the LLM ---
        llm = ChatOpenAI(model="gpt-5-mini", temperature=0.7, api_key=OPENAI_API_KEY)

        # --- b. Create a Prompt Template ---
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", "You are a world-class SEO content strategist. Your task is to create a comprehensive, strategically differentiated content outline."),
            ("user", """Analyze the following content from the top 5 search results for the keyword "{keyword}":
{competitor_content}

Based on this analysis, create a detailed, hierarchical outline for a new article that can outperform the competition. The outline must include:
- A compelling H1 title.
- A list of H2 headings.
- For each H2, a list of H3 subheadings.
- Under each H3, provide a brief (1-2 sentences) description of the key points, topics, or questions to be covered.

The outline should be structured to provide maximum value to the reader and cover the topic comprehensively, while also identifying content gaps in the existing articles. Format the output as clean markdown.
""")
        ])
        
        # --- c. Create the Output Parser ---
        output_parser = StrOutputParser()

        # --- d. Create and Invoke the Chain ---
        chain = prompt_template | llm | output_parser
        message = chain.invoke({
            "keyword": keyword,
            "competitor_content": competitor_content
        })
        
        # 4. Save the generated outline (Unchanged)
        article_title = f"Outline for: {keyword}"
        crud.create_article_for_project(db, title=article_title, content=message, project_id=project_id)

        # 5. Update project status to COMPLETED (Unchanged)
        crud.update_project_status(db, project_id=project_id, status=schemas.ProjectStatus.COMPLETED)
        print("Outline generation complete and saved.")
        return {"status": "SUCCESS", "outline": message}

    except Exception as e:
        print(f"Task failed: {e}")
        crud.update_project_status(db, project_id=project_id, status=schemas.ProjectStatus.FAILED)
        return {"status": "FAILURE", "error": str(e)}
    finally:
        db.close()