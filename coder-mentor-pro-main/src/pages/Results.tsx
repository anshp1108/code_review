import { useEffect, useState } from "react";
import { useParams, useLocation, Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  FileCode, 
  AlertTriangle, 
  CheckCircle2, 
  Info,
  ArrowLeft,
  BarChart3,
  Brain,
  AlertCircle,
  Lightbulb
} from "lucide-react";
import Navigation from "@/components/Navigation";
import { useToast } from "@/hooks/use-toast";

interface AnalysisReport {
  original_filename: string;
  saved_filename: string;
  timestamp: string;
  analysis: {
    basic_metrics: {
      total_lines: number;
      code_lines: number;
      blank_lines: number;
      comment_lines: number;
      average_line_length: number;
      long_lines: number[];
      comment_ratio: number;
    };
    language_specific: {
      functions: any[];
      classes: any[];
      imports: any[];
      function_count: number;
      class_count: number;
      import_count: number;
      potential_issues: string[];
    };
    filename: string;
    language: string;
  };
  llm_review: {
    review_text: string;
    review_html?: string; // Added support for HTML content
    language: string;
    model_used: string;
    suggestions: string[];
    severity_levels: {
      high: number;
      medium: number;
      low: number;
    };
  };
}

const Results = () => {
  const { filename } = useParams<{ filename: string }>();
  const location = useLocation();
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    // Get report from navigation state (passed from Upload page)
    const reportData = location.state?.report as AnalysisReport | undefined;

    if (reportData) {
      setReport(reportData);
      setIsLoading(false);
      return;
    }

    // Otherwise, fetch the report from the backend API
    const fetchReport = async () => {
      if (!filename) {
        toast({
          title: "No report specified",
          description: "Please upload a file first",
          variant: "destructive",
        });
        setIsLoading(false);
        return;
      }

      try {
        const API_BASE = (import.meta.env as any).VITE_API_URL || 'http://localhost:5001';
        const res = await fetch(`${API_BASE}/review/${filename}`, {
          headers: { Accept: 'application/json' },
        });

        if (!res.ok) {
          throw new Error('Failed to fetch report');
        }

        const body = await res.json();
        if (body.success && body.report) {
          setReport(body.report as AnalysisReport);
        } else {
          throw new Error(body.error || 'Report not found');
        }
      } catch (err) {
        console.error('Error fetching report:', err);
        toast({
          title: 'Failed to load report',
          description: err instanceof Error ? err.message : String(err),
          variant: 'destructive',
        });
      } finally {
        setIsLoading(false);
      }
    };

    fetchReport();
  }, [filename, location.state, toast]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background">
        <Navigation />
        <div className="container mx-auto px-4 py-12 flex items-center justify-center min-h-[60vh]">
          <div className="text-center space-y-4">
            <div className="w-16 h-16 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-xl text-muted-foreground">Loading analysis results...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="min-h-screen bg-background">
        <Navigation />
        <div className="container mx-auto px-4 py-12">
          <Card className="max-w-2xl mx-auto text-center p-12">
            <AlertCircle className="h-16 w-16 text-destructive mx-auto mb-4" />
            <h2 className="text-2xl font-bold mb-4">Report Not Found</h2>
            <p className="text-muted-foreground mb-6">
              The requested analysis report could not be found.
            </p>
            <Button asChild>
              <Link to="/upload">
                <ArrowLeft className="mr-2 h-4 w-4" />
                Upload New File
              </Link>
            </Button>
          </Card>
        </div>
      </div>
    );
  }

  const { analysis, llm_review } = report;
  const totalIssues = llm_review.severity_levels.high + llm_review.severity_levels.medium + llm_review.severity_levels.low;

  return (
    <div className="min-h-screen bg-background">
      <Navigation />
      
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-6xl mx-auto space-y-8">
          {/* Header */}
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <Button variant="ghost" asChild className="mb-4">
                <Link to="/upload">
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Back to Upload
                </Link>
              </Button>
              <h1 className="text-4xl font-bold">Analysis Results</h1>
              <div className="flex items-center gap-3 text-muted-foreground">
                <FileCode className="h-5 w-5" />
                <span className="text-lg">{report.original_filename}</span>
                <Badge variant="outline">{analysis.language}</Badge>
              </div>
            </div>
          </div>

          {/* Summary Cards */}
          <div className="grid md:grid-cols-4 gap-4">
            <Card className="shadow-soft">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Total Lines</p>
                    <p className="text-3xl font-bold">{analysis.basic_metrics.total_lines}</p>
                  </div>
                  <BarChart3 className="h-8 w-8 text-primary" />
                </div>
              </CardContent>
            </Card>
            
            <Card className="shadow-soft">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Code Quality</p>
                    <p className="text-3xl font-bold">
                      {Math.round((1 - totalIssues / 20) * 100)}%
                    </p>
                  </div>
                  <CheckCircle2 className="h-8 w-8 text-success" />
                </div>
              </CardContent>
            </Card>
            
            <Card className="shadow-soft">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Issues Found</p>
                    <p className="text-3xl font-bold">{totalIssues}</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-warning" />
                </div>
              </CardContent>
            </Card>
            
            <Card className="shadow-soft">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Comment Ratio</p>
                    <p className="text-3xl font-bold">
                      {Math.round(analysis.basic_metrics.comment_ratio * 100)}%
                    </p>
                  </div>
                  <Info className="h-8 w-8 text-accent" />
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Detailed Analysis */}
          <Tabs defaultValue="metrics" className="space-y-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="metrics">Code Metrics</TabsTrigger>
              <TabsTrigger value="review">AI Review</TabsTrigger>
              <TabsTrigger value="suggestions">Suggestions</TabsTrigger>
            </TabsList>

            <TabsContent value="metrics" className="space-y-6">
              <Card className="shadow-medium">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5" />
                    Basic Metrics
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid md:grid-cols-2 gap-6">
                    <div className="space-y-3">
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Total Lines</span>
                        <span className="font-semibold">{analysis.basic_metrics.total_lines}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Code Lines</span>
                        <span className="font-semibold">{analysis.basic_metrics.code_lines}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Blank Lines</span>
                        <span className="font-semibold">{analysis.basic_metrics.blank_lines}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Comment Lines</span>
                        <span className="font-semibold">{analysis.basic_metrics.comment_lines}</span>
                      </div>
                    </div>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Avg Line Length</span>
                        <span className="font-semibold">{analysis.basic_metrics.average_line_length.toFixed(2)}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Long Lines</span>
                        <span className="font-semibold">{analysis.basic_metrics.long_lines.length}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-border">
                        <span className="text-muted-foreground">Comment Ratio</span>
                        <span className="font-semibold">{Math.round(analysis.basic_metrics.comment_ratio * 100)}%</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card className="shadow-medium">
                <CardHeader>
                  <CardTitle>Language-Specific Analysis</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-3 gap-6">
                    <div className="text-center p-6 rounded-lg bg-muted/50">
                      <p className="text-3xl font-bold text-primary mb-2">{analysis.language_specific.function_count}</p>
                      <p className="text-sm text-muted-foreground">Functions</p>
                    </div>
                    <div className="text-center p-6 rounded-lg bg-muted/50">
                      <p className="text-3xl font-bold text-primary mb-2">{analysis.language_specific.class_count}</p>
                      <p className="text-sm text-muted-foreground">Classes</p>
                    </div>
                    <div className="text-center p-6 rounded-lg bg-muted/50">
                      <p className="text-3xl font-bold text-primary mb-2">{analysis.language_specific.import_count}</p>
                      <p className="text-sm text-muted-foreground">Imports</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {analysis.basic_metrics.long_lines.length > 0 && (
                <Card className="shadow-medium border-warning/30">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-warning">
                      <AlertTriangle className="h-5 w-5" />
                      Long Lines Detected
                    </CardTitle>
                    <CardDescription>
                      Lines exceeding recommended length (found on lines: {analysis.basic_metrics.long_lines.join(', ')})
                    </CardDescription>
                  </CardHeader>
                </Card>
              )}
            </TabsContent>

            <TabsContent value="review" className="space-y-6">
              <Card className="shadow-medium">
                <CardHeader className="border-b bg-muted/30">
                  <div className="flex items-center justify-between">
                    <CardTitle className="flex items-center gap-2">
                      <Brain className="h-5 w-5 text-primary" />
                      AI-Powered Review
                    </CardTitle>
                    <Badge variant="secondary" className="font-mono">
                      {llm_review.model_used}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="p-8">
                  {llm_review.review_html ? (
                    <div 
                      className="text-[15px] leading-relaxed max-w-none"
                      dangerouslySetInnerHTML={{ __html: llm_review.review_html }} 
                    />
                  ) : (
                    <div className="whitespace-pre-wrap text-sm leading-relaxed text-muted-foreground">
                      {llm_review.review_text}
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Severity Grid */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                 <Card className="bg-destructive/5 border-destructive/20 shadow-sm">
                    <CardContent className="p-4 flex items-center justify-between">
                        <div className="flex items-center gap-2">
                            <AlertTriangle className="h-5 w-5 text-destructive" />
                            <span className="font-semibold text-destructive">High Severity</span>
                        </div>
                        <span className="text-2xl font-bold text-destructive">{llm_review.severity_levels.high}</span>
                    </CardContent>
                 </Card>
                 
                 <Card className="bg-warning/5 border-warning/20 shadow-sm">
                    <CardContent className="p-4 flex items-center justify-between">
                        <div className="flex items-center gap-2">
                            <AlertCircle className="h-5 w-5 text-warning" />
                            <span className="font-semibold text-warning-foreground">Medium Severity</span>
                        </div>
                        <span className="text-2xl font-bold text-warning-foreground">{llm_review.severity_levels.medium}</span>
                    </CardContent>
                 </Card>

                 <Card className="bg-accent/5 border-accent/20 shadow-sm">
                    <CardContent className="p-4 flex items-center justify-between">
                        <div className="flex items-center gap-2">
                            <Info className="h-5 w-5 text-accent" />
                            <span className="font-semibold text-accent-foreground">Low Severity</span>
                        </div>
                        <span className="text-2xl font-bold text-accent-foreground">{llm_review.severity_levels.low}</span>
                    </CardContent>
                 </Card>
              </div>
            </TabsContent>

            <TabsContent value="suggestions" className="space-y-6">
              <Card className="shadow-medium">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Lightbulb className="h-5 w-5 text-yellow-500" />
                    Actionable Suggestions
                  </CardTitle>
                  <CardDescription>
                    {llm_review.suggestions.length} recommendations to improve your code
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {llm_review.suggestions.length > 0 ? (
                      llm_review.suggestions.map((suggestion, index) => (
                        <div 
                          key={index} 
                          className="flex gap-4 p-4 rounded-lg bg-muted/30 border border-border/50 hover:bg-muted/50 transition-colors"
                        >
                          <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-sm font-bold shadow-sm">
                            {index + 1}
                          </div>
                          {/* Render HTML content for formatting */}
                          <div 
                            className="text-sm leading-relaxed pt-1.5 text-foreground/90"
                            dangerouslySetInnerHTML={{ __html: suggestion }}
                          />
                        </div>
                      ))
                    ) : (
                      <div className="text-center py-8 text-muted-foreground">
                        No specific suggestions found.
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>

          {/* Actions */}
          <Card className="shadow-medium">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold mb-1">Ready to analyze another file?</h3>
                  <p className="text-sm text-muted-foreground">Upload a new code file for analysis</p>
                </div>
                <Button asChild size="lg" className="shadow-soft hover:shadow-medium transition-smooth">
                  <Link to="/upload">
                    Upload New File
                  </Link>
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Results;