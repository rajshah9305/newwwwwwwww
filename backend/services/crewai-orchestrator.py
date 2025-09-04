#!/usr/bin/env python3
import os
import sys
import json
import asyncio
import time
from typing import Dict, List, Any, Optional
from crewai import Agent, Task, Crew, LLM
from .cerebras_client import CerebrasClient

class CrewAIOrchestrator:
    def __init__(self, project_id: str, prompt: str, cerebras_client: Optional[CerebrasClient] = None):
        self.project_id = project_id
        self.prompt = prompt
        self.cerebras_client = cerebras_client or CerebrasClient()
        self.agents = self._create_agents()
        
    def _create_agents(self) -> Dict[str, Agent]:
        """Create specialized CrewAI agents for UI generation"""
        
        # Architect Agent - UI/UX Structure
        architect = Agent(
            role="UI/UX Architect",
            goal="Design comprehensive UI structures and layouts",
            backstory="Expert in modern web design patterns, user experience, and interface architecture. Specializes in creating scalable, accessible UI designs.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=True
        )
        
        # Style Curator Agent - Colors & Typography
        style_curator = Agent(
            role="Style Curator",
            goal="Create cohesive visual design systems",
            backstory="Master of color theory, typography, and visual hierarchy. Creates elegant, professional design systems that enhance user engagement.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=False
        )
        
        # Code Generator Agent - Production Code
        code_generator = Agent(
            role="Code Generator",
            goal="Generate production-ready React components",
            backstory="Senior frontend developer with expertise in React, Next.js, and Tailwind CSS. Writes clean, performant, and maintainable code.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=False
        )
        
        # Previewer Agent - Live Rendering
        previewer = Agent(
            role="Previewer",
            goal="Render live UI previews and validate designs",
            backstory="Specialist in browser rendering, responsive design, and cross-browser compatibility. Ensures designs work perfectly across devices.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=False
        )
        
        # QA Tester Agent - Quality Assurance
        qa_tester = Agent(
            role="QA Tester",
            goal="Validate accessibility, performance, and user experience",
            backstory="Quality assurance expert focusing on web accessibility (WCAG), performance optimization, and usability testing.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=False
        )
        
        # Exporter Agent - Code Export
        exporter = Agent(
            role="Exporter",
            goal="Package and export production-ready code",
            backstory="DevOps specialist who packages code into deployable formats, creates documentation, and ensures code quality standards.",
            llm=self.cerebras_client.get_llm(),
            verbose=True,
            allow_delegation=False
        )
        
        return {
            'architect': architect,
            'style_curator': style_curator,
            'code_generator': code_generator,
            'previewer': previewer,
            'qa_tester': qa_tester,
            'exporter': exporter
        }
    
    def _create_tasks(self, preview_type: str) -> List[Task]:
        """Create tasks for generating a specific UI preview type"""
        
        # Architecture Task
        architecture_task = Task(
            description=f"""
            Analyze the user prompt: "{self.prompt}"
            Create a detailed UI architecture for a {preview_type} design.
            
            Requirements:
            - Define component hierarchy and layout structure
            - Specify responsive breakpoints and grid systems
            - Identify key interactive elements and user flows
            - Ensure modern web design best practices
            
            Output: Detailed architectural specification in JSON format
            """,
            agent=self.agents['architect'],
            expected_output="JSON specification with component structure, layout details, and interaction patterns"
        )
        
        # Style Curation Task
        style_task = Task(
            description=f"""
            Based on the architectural specification, create a comprehensive style guide for the {preview_type} design.
            
            Requirements:
            - Define color palette (primary, secondary, accent colors)
            - Specify typography (font families, sizes, weights)
            - Create spacing and sizing scales
            - Define component states (hover, focus, active)
            - Ensure high contrast ratios for accessibility
            
            Output: Complete style guide with CSS custom properties
            """,
            agent=self.agents['style_curator'],
            expected_output="CSS custom properties and Tailwind configuration for the design system"
        )
        
        # Code Generation Task
        code_generation_task = Task(
            description=f"""
            Generate production-ready React/Next.js code for the {preview_type} design.
            
            Requirements:
            - Use React functional components with TypeScript
            - Implement with Tailwind CSS classes
            - Include proper SEO meta tags and semantic HTML
            - Add interactive states and animations
            - Ensure mobile-first responsive design
            - Follow React best practices and performance optimization
            
            Output: Complete React component code with all necessary imports
            """,
            agent=self.agents['code_generator'],
            expected_output="Production-ready React/TypeScript component code"
        )
        
        # Preview Rendering Task
        preview_task = Task(
            description=f"""
            Create HTML preview of the {preview_type} design for live rendering.
            
            Requirements:
            - Generate standalone HTML with embedded CSS
            - Ensure cross-browser compatibility
            - Optimize for fast rendering
            - Include interactive elements demonstration
            - Add viewport meta tags for mobile rendering
            
            Output: Standalone HTML file ready for iframe rendering
            """,
            agent=self.agents['previewer'],
            expected_output="Complete HTML file with embedded styles for live preview"
        )
        
        return [architecture_task, style_task, code_generation_task, preview_task]
    
    async def generate_preview(self, preview_type: str) -> Dict[str, Any]:
        """Generate a single UI preview using CrewAI orchestration"""
        
        self._send_agent_update('architect', 'active', 10, f'Analyzing {preview_type} requirements')
        
        try:
            # Create tasks for this preview type
            tasks = self._create_tasks(preview_type)
            
            # Create crew with agents and tasks
            crew = Crew(
                agents=list(self.agents.values()),
                tasks=tasks,
                verbose=True,
                process="sequential"
            )
            
            self._send_agent_update('architect', 'active', 25, f'Structuring {preview_type} layout')
            
            # Execute the crew
            start_time = time.time()
            result = crew.kickoff()
            generation_time = int((time.time() - start_time) * 1000)
            
            self._send_agent_update('code_generator', 'active', 75, f'Generating {preview_type} code')
            
            # Extract results
            architecture = tasks[0].output if tasks[0].output else ""
            styles = tasks[1].output if tasks[1].output else ""
            code = tasks[2].output if tasks[2].output else ""
            html = tasks[3].output if tasks[3].output else ""
            
            self._send_agent_update('previewer', 'active', 90, f'Rendering {preview_type} preview')
            
            # Send preview update
            self._send_preview_update(preview_type, 'complete', code, html, generation_time)
            
            self._send_agent_update('previewer', 'complete', 100, f'Completed {preview_type}')
            
            return {
                'preview_type': preview_type,
                'architecture': architecture,
                'styles': styles,
                'code': code,
                'html': html,
                'generation_time': generation_time
            }
            
        except Exception as e:
            self._send_preview_update(preview_type, 'error', None, None, None)
            self._send_agent_update('architect', 'idle', 0, 'Error occurred')
            raise e
    
    async def orchestrate_generation(self):
        """Orchestrate the generation of all 4 UI previews"""
        
        preview_types = ['hero-focused', 'feature-grid', 'social-proof', 'minimalist']
        
        # Initialize system message
        self._send_system_message("CrewAI orchestration started. Generating 4 UI previews...")
        
        # Generate previews concurrently
        tasks = []
        for preview_type in preview_types:
            self._send_preview_update(preview_type, 'generating', None, None, None)
            task = asyncio.create_task(self.generate_preview(preview_type))
            tasks.append(task)
        
        # Wait for all previews to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Send completion message
        successful_previews = [r for r in results if not isinstance(r, Exception)]
        self._send_system_message(f"Generation complete. {len(successful_previews)}/4 previews generated successfully.")
        
        return results
    
    def _send_agent_update(self, agent_name: str, status: str, progress: int, task: str):
        """Send agent status update"""
        update = {
            'type': 'agent_update',
            'agent': agent_name,
            'status': status,
            'progress': progress,
            'task': task
        }
        print(json.dumps(update), flush=True)
    
    def _send_preview_update(self, preview_type: str, status: str, code: str = None, html: str = None, generation_time: int = None):
        """Send preview status update"""
        update = {
            'type': 'preview_update',
            'previewType': preview_type,
            'status': status,
            'code': code,
            'html': html,
            'generationTime': generation_time
        }
        print(json.dumps(update), flush=True)
    
    def _send_system_message(self, message: str):
        """Send system message"""
        update = {
            'type': 'system_message',
            'message': message
        }
        print(json.dumps(update), flush=True)

async def main():
    if len(sys.argv) != 3:
        print("Usage: python crewai-orchestrator.py <project_id> <prompt>")
        sys.exit(1)
    
    project_id = sys.argv[1]
    prompt = sys.argv[2]
    
    orchestrator = CrewAIOrchestrator(project_id, prompt)
    await orchestrator.orchestrate_generation()

if __name__ == "__main__":
    asyncio.run(main())
