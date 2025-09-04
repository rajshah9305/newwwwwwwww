#!/usr/bin/env python3
"""
Demo data generator for UI Design Studio
Creates sample data for demonstration purposes
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any

def generate_demo_data() -> Dict[str, Any]:
    """Generate comprehensive demo data"""
    
    # Sample users
    users = [
        {
            "id": str(uuid.uuid4()),
            "email": "demo@example.com",
            "full_name": "Demo User",
            "hashed_password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/4.5.6.7",
            "created_at": datetime.utcnow() - timedelta(days=7)
        }
    ]
    
    # Sample projects
    projects = [
        {
            "id": str(uuid.uuid4()),
            "user_id": users[0]["id"],
            "name": "E-commerce Landing Page",
            "description": "Modern e-commerce landing page with hero section, product showcase, and testimonials",
            "status": "active",
            "created_at": datetime.utcnow() - timedelta(days=5)
        },
        {
            "id": str(uuid.uuid4()),
            "user_id": users[0]["id"],
            "name": "SaaS Dashboard",
            "description": "Clean SaaS dashboard with analytics, user management, and settings",
            "status": "active",
            "created_at": datetime.utcnow() - timedelta(days=3)
        },
        {
            "id": str(uuid.uuid4()),
            "user_id": users[0]["id"],
            "name": "Portfolio Website",
            "description": "Personal portfolio website with projects, about section, and contact form",
            "status": "completed",
            "created_at": datetime.utcnow() - timedelta(days=1)
        }
    ]
    
    # Sample agents
    agents = [
        {
            "id": "architect",
            "name": "architect",
            "role": "UI/UX Architect",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to design UI structures",
            "created_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "id": "style_curator",
            "name": "style_curator",
            "role": "Style Curator",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to create design systems",
            "created_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "id": "code_generator",
            "name": "code_generator",
            "role": "Code Generator",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to generate React code",
            "created_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "id": "previewer",
            "name": "previewer",
            "role": "Previewer",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to render live previews",
            "created_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "id": "qa_tester",
            "name": "qa_tester",
            "role": "QA Tester",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to validate designs",
            "created_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "id": "exporter",
            "name": "exporter",
            "role": "Exporter",
            "status": "idle",
            "progress": 0,
            "current_task": "Ready to package code",
            "created_at": datetime.utcnow() - timedelta(days=10)
        }
    ]
    
    # Sample previews
    previews = []
    preview_types = ["hero-focused", "feature-grid", "social-proof", "minimalist"]
    
    for project in projects:
        for i, preview_type in enumerate(preview_types):
            preview = {
                "id": str(uuid.uuid4()),
                "project_id": project["id"],
                "name": preview_type.replace("-", " ").title(),
                "type": preview_type,
                "status": "complete" if project["status"] == "completed" else "queued",
                "generated_code": generate_sample_code(preview_type, project["name"]),
                "preview_html": generate_sample_html(preview_type, project["name"]),
                "generation_time": 5000 + (i * 1000),
                "created_at": datetime.utcnow() - timedelta(days=project["id"].count("a"))
            }
            previews.append(preview)
    
    # Sample chat messages
    messages = []
    for project in projects:
        project_messages = [
            {
                "id": str(uuid.uuid4()),
                "project_id": project["id"],
                "sender": "user",
                "sender_name": "Demo User",
                "content": f"Please generate a {project['name'].lower()} design",
                "created_at": datetime.utcnow() - timedelta(days=project["id"].count("a"))
            },
            {
                "id": str(uuid.uuid4()),
                "project_id": project["id"],
                "sender": "system",
                "sender_name": "AI Assistant",
                "content": f"I'll help you create a {project['name'].lower()}. Let me start by analyzing your requirements and generating multiple design variations.",
                "created_at": datetime.utcnow() - timedelta(days=project["id"].count("a")) + timedelta(minutes=1)
            }
        ]
        messages.extend(project_messages)
    
    return {
        "users": users,
        "projects": projects,
        "agents": agents,
        "previews": previews,
        "messages": messages
    }

def generate_sample_code(preview_type: str, project_name: str) -> str:
    """Generate sample React code for a preview type"""
    
    component_name = preview_type.replace("-", "").replace(" ", "").title()
    
    if preview_type == "hero-focused":
        return f"""
import React from 'react';
import {{ useState }} from 'react';

const {component_name}Component = () => {{
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">{project_name}</h1>
            </div>
            <div className="hidden md:block">
              <div className="ml-10 flex items-baseline space-x-4">
                <a href="#" className="text-gray-900 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Home</a>
                <a href="#" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Features</a>
                <a href="#" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">About</a>
                <a href="#" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Contact</a>
              </div>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center">
          <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
            Welcome to {project_name}
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Experience the future of web design with our AI-powered platform. 
            Create stunning, responsive interfaces in minutes, not hours.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button className="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium">
              Get Started
            </button>
            <button className="border border-gray-300 text-gray-700 px-8 py-3 rounded-lg hover:bg-gray-50 transition-colors font-medium">
              Learn More
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}};

export default {component_name}Component;
"""
    
    elif preview_type == "feature-grid":
        return f"""
import React from 'react';

const {component_name}Component = () => {{
  const features = [
    {{
      title: "AI-Powered Design",
      description: "Generate beautiful UI designs using advanced AI algorithms",
      icon: "🎨"
    }},
    {{
      title: "Real-time Collaboration",
      description: "Work together with your team in real-time",
      icon: "👥"
    }},
    {{
      title: "Responsive Design",
      description: "Create designs that work on all devices",
      icon: "📱"
    }},
    {{
      title: "Export Ready",
      description: "Export your designs as production-ready code",
      icon: "⚡"
    }}
  ];

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Why Choose {project_name}?
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Our platform combines cutting-edge technology with intuitive design to deliver exceptional results.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {{features.map((feature, index) => (
            <div key={{index}} className="text-center p-6 rounded-lg border border-gray-200 hover:shadow-lg transition-shadow">
              <div className="text-4xl mb-4">{{feature.icon}}</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">{{feature.title}}</h3>
              <p className="text-gray-600">{{feature.description}}</p>
            </div>
          ))}}
        </div>
      </div>
    </div>
  );
}};

export default {component_name}Component;
"""
    
    elif preview_type == "social-proof":
        return f"""
import React from 'react';

const {component_name}Component = () => {{
  const testimonials = [
    {{
      name: "Sarah Johnson",
      role: "Product Manager",
      company: "TechCorp",
      content: "{project_name} has revolutionized how we approach UI design. The AI-generated designs are consistently high-quality and save us hours of work.",
      avatar: "👩‍💼"
    }},
    {{
      name: "Michael Chen",
      role: "Frontend Developer",
      company: "StartupXYZ",
      content: "The real-time collaboration features are incredible. Our team can work together seamlessly, and the export functionality is flawless.",
      avatar: "👨‍💻"
    }},
    {{
      name: "Emily Rodriguez",
      role: "Design Lead",
      company: "CreativeAgency",
      content: "As a designer, I was skeptical about AI-generated designs, but {project_name} has exceeded all my expectations. It's like having a design assistant that never sleeps.",
      avatar: "👩‍🎨"
    }}
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Trusted by Thousands of Developers
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Join the growing community of developers and designers who are creating amazing UIs with {project_name}.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {{testimonials.map((testimonial, index) => (
            <div key={{index}} className="bg-white p-8 rounded-lg shadow-sm border border-gray-200">
              <div className="flex items-center mb-4">
                <div className="text-3xl mr-4">{{testimonial.avatar}}</div>
                <div>
                  <h4 className="font-semibold text-gray-900">{{testimonial.name}}</h4>
                  <p className="text-sm text-gray-600">{{testimonial.role}} at {{testimonial.company}}</p>
                </div>
              </div>
              <p className="text-gray-700 italic">"{testimonial.content}"</p>
            </div>
          ))}}
        </div>

        <div className="text-center mt-16">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">10K+</div>
              <div className="text-gray-600">Active Users</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">50K+</div>
              <div className="text-gray-600">Designs Created</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">99.9%</div>
              <div className="text-gray-600">Uptime</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">4.9/5</div>
              <div className="text-gray-600">User Rating</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}};

export default {component_name}Component;
"""
    
    else:  # minimalist
        return f"""
import React from 'react';

const {component_name}Component = () => {{
  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="text-center">
          <h1 className="text-5xl md:text-6xl font-light text-gray-900 mb-8">
            {project_name}
          </h1>
          <p className="text-xl text-gray-600 mb-12 max-w-2xl mx-auto leading-relaxed">
            Simplicity is the ultimate sophistication. 
            Create beautiful, functional designs that speak for themselves.
          </p>
          
          <div className="space-y-4">
            <button className="bg-black text-white px-12 py-4 rounded-none hover:bg-gray-800 transition-colors font-light text-lg">
              Get Started
            </button>
            <div className="text-sm text-gray-500">
              Free forever • No credit card required
            </div>
          </div>
        </div>

        <div className="mt-24 grid grid-cols-1 md:grid-cols-3 gap-12">
          <div className="text-center">
            <div className="w-16 h-16 bg-gray-100 rounded-full mx-auto mb-6 flex items-center justify-center">
              <span className="text-2xl">⚡</span>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Fast</h3>
            <p className="text-gray-600">Generate designs in seconds, not hours</p>
          </div>
          
          <div className="text-center">
            <div className="w-16 h-16 bg-gray-100 rounded-full mx-auto mb-6 flex items-center justify-center">
              <span className="text-2xl">🎯</span>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Precise</h3>
            <p className="text-gray-600">Pixel-perfect designs every time</p>
          </div>
          
          <div className="text-center">
            <div className="w-16 h-16 bg-gray-100 rounded-full mx-auto mb-6 flex items-center justify-center">
              <span className="text-2xl">✨</span>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Beautiful</h3>
            <p className="text-gray-600">Stunning designs that impress</p>
          </div>
        </div>
      </div>
    </div>
  );
}};

export default {component_name}Component;
"""

def generate_sample_html(preview_type: str, project_name: str) -> str:
    """Generate sample HTML for a preview type"""
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{preview_type.title()} Preview - {project_name}</title>
    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body {{ margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
    </style>
</head>
<body>
    <div id="root"></div>
    <script type="text/babel">
        {generate_sample_code(preview_type, project_name)}
        
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(React.createElement({preview_type.replace('-', '').replace(' ', '').title()}Component));
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    demo_data = generate_demo_data()
    
    # Save to JSON files
    with open("demo_users.json", "w") as f:
        json.dump(demo_data["users"], f, indent=2, default=str)
    
    with open("demo_projects.json", "w") as f:
        json.dump(demo_data["projects"], f, indent=2, default=str)
    
    with open("demo_agents.json", "w") as f:
        json.dump(demo_data["agents"], f, indent=2, default=str)
    
    with open("demo_previews.json", "w") as f:
        json.dump(demo_data["previews"], f, indent=2, default=str)
    
    with open("demo_messages.json", "w") as f:
        json.dump(demo_data["messages"], f, indent=2, default=str)
    
    print("Demo data generated successfully!")
    print(f"Generated {len(demo_data['users'])} users")
    print(f"Generated {len(demo_data['projects'])} projects")
    print(f"Generated {len(demo_data['agents'])} agents")
    print(f"Generated {len(demo_data['previews'])} previews")
    print(f"Generated {len(demo_data['messages'])} messages")
