import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { 
  Brain, 
  Shield, 
  FileText, 
  Sparkles, 
  Upload, 
  Cpu, 
  CheckCircle2,
  ArrowRight 
} from "lucide-react";
import Navigation from "@/components/Navigation";

const Home = () => {
  const features = [
    {
      icon: Sparkles,
      title: "Smart Analysis",
      description: "Comprehensive code structure analysis with language-specific insights and metrics."
    },
    {
      icon: Brain,
      title: "AI Recommendations",
      description: "Get intelligent suggestions for improving code quality, readability, and performance."
    },
    {
      icon: Shield,
      title: "Security Review",
      description: "Identify potential security vulnerabilities and best practice violations."
    },
    {
      icon: FileText,
      title: "Detailed Reports",
      description: "Receive comprehensive review reports with actionable insights and metrics."
    }
  ];

  const steps = [
    {
      number: "1",
      title: "Upload Your Code",
      description: "Select and upload your source code files for analysis"
    },
    {
      number: "2",
      title: "AI Analysis",
      description: "Our AI analyzes your code for structure, quality, and best practices"
    },
    {
      number: "3",
      title: "Review Results",
      description: "Get detailed feedback and recommendations for improvement"
    }
  ];

  const languages = [
    "Python", "JavaScript", "Java", "C++", "C", "C#", 
    "PHP", "Ruby", "Go", "Rust", "Swift", "TypeScript"
  ];

  return (
    <div className="min-h-screen bg-background">
      <Navigation />
      
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-accent/5 to-transparent" />
        <div className="container mx-auto px-4 py-20 relative">
          <div className="max-w-4xl mx-auto text-center space-y-8">
            <div className="inline-block">
              <span className="px-4 py-2 rounded-full bg-accent/10 text-accent text-sm font-medium">
                AI-Powered Code Review Assistant
              </span>
            </div>
            <h1 className="text-5xl md:text-6xl font-bold leading-tight">
              Automate your code reviews with{" "}
              <span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
                intelligent analysis
              </span>
            </h1>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Best practices recommendations, and detailed feedback powered by advanced language models.
            </p>
            <div className="flex gap-4 justify-center">
            <Button size="lg" asChild className="shadow-medium hover:shadow-glow transition-smooth">
              <Link to="/upload">
                <Upload className="mr-2 h-5 w-5" />
                Start Code Review
              </Link>
            </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="container mx-auto px-4 py-20">
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <Card 
              key={index} 
              className="border-border hover:border-primary/50 transition-smooth shadow-soft hover:shadow-medium group"
            >
              <CardContent className="p-6 space-y-4">
                <div className="p-3 rounded-xl bg-primary/10 w-fit group-hover:bg-primary/20 transition-smooth">
                  <feature.icon className="h-6 w-6 text-primary" />
                </div>
                <h3 className="text-xl font-semibold">{feature.title}</h3>
                <p className="text-muted-foreground">{feature.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* How it Works */}
      <section className="container mx-auto px-4 py-20">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">Get Started</h2>
          <p className="text-xl text-muted-foreground">Three simple steps to better code</p>
        </div>
        <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {steps.map((step, index) => (
            <div key={index} className="relative">
              <Card className="border-border shadow-soft h-full">
                <CardContent className="p-8 space-y-4">
                  <div className="w-12 h-12 rounded-full bg-gradient-hero flex items-center justify-center text-white text-xl font-bold">
                    {step.number}
                  </div>
                  <h3 className="text-2xl font-semibold">{step.title}</h3>
                  <p className="text-muted-foreground">{step.description}</p>
                </CardContent>
              </Card>
              {index < steps.length - 1 && (
                <div className="hidden md:block absolute top-1/2 -right-4 transform -translate-y-1/2 z-10">
                  <ArrowRight className="h-8 w-8 text-accent" />
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* Supported Languages */}
      <section className="container mx-auto px-4 py-20">
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold mb-4">Supported Languages</h2>
          <p className="text-xl text-muted-foreground">
            Works with all major programming languages
          </p>
        </div>
        <div className="flex flex-wrap justify-center gap-4 max-w-4xl mx-auto">
          {languages.map((lang, index) => (
            <div
              key={index}
              className="px-6 py-3 rounded-lg bg-card border border-border hover:border-primary/50 transition-smooth shadow-soft"
            >
              <span className="font-medium">{lang}</span>
            </div>
          ))}
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-4 py-20">
        <Card className="border-primary/20 shadow-medium overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-primary/10 via-accent/10 to-transparent" />
          <CardContent className="p-12 text-center relative">
            <h2 className="text-4xl font-bold mb-4">Ready to improve your code?</h2>
            <p className="text-xl text-muted-foreground mb-8">
              Upload your code and get instant AI-powered insights
            </p>
            <Button size="lg" asChild className="shadow-medium hover:shadow-glow transition-smooth">
              <Link to="/upload">
                <Upload className="mr-2 h-5 w-5" />
                Start Code Review
              </Link>
            </Button>
          </CardContent>
        </Card>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="container mx-auto px-4 text-center text-muted-foreground">
          <p>© 2025 Code Review Assistant. Powered by AI for better code quality.</p>
        </div>
      </footer>
    </div>
  );
};

export default Home;
