import { Switch, Route, Router as WouterRouter } from "wouter";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import Home from "@/pages/Home";
import Analyze from "@/pages/Analyze";
import Risk from "@/pages/Risk";
import Debug from "@/pages/Debug";
import Component from "@/pages/Component";
import ImageAnalysis from "@/pages/ImageAnalysis";
import SmartAnalysis from "@/pages/SmartAnalysis";
import NotFound from "@/pages/not-found";

const queryClient = new QueryClient();

function Router() {
  return (
    <Switch>
      <Route path="/" component={Home} />
      <Route path="/analyze" component={Analyze} />
      <Route path="/risk" component={Risk} />
      <Route path="/debug" component={Debug} />
      <Route path="/component" component={Component} />
      <Route path="/image" component={ImageAnalysis} />
      <Route path="/smart" component={SmartAnalysis} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <WouterRouter base={import.meta.env.BASE_URL.replace(/\/$/, "")}>
        <Router />
      </WouterRouter>
    </QueryClientProvider>
  );
}

export default App;
