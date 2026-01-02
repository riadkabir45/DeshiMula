#!/bin/env python3
import argparse
import math
import pandas as pd
from collections import defaultdict
import json


class CompanyMetricsGenerator:
    """Generate company performance metrics based on post reviews"""
    
    def __init__(self, csv_file="processed_data.csv", use_exp: bool = False):
        """Initialize with CSV data"""
        self.df = pd.read_csv(csv_file)
        self.company_metrics = {}
        self.use_exp = use_exp
        
    def calculate_metrics(self):
        """Calculate metrics for each company using per-post scoring"""

        grouped = self.df.groupby("Company")

        for company_name, group in grouped:
            badges = group["Badge"].tolist()
            pos_rates = group["Positive Rate"].astype(int).tolist()
            neg_rates = group["Negative Rate"].astype(int).tolist()
            posts = group["Post"].tolist()

            post_scores = [self._score_post(row) for _, row in group.iterrows()]
            total_posts = len(group)
            total_pos = sum(pos_rates)
            total_neg = sum(neg_rates)
            total_margin = sum([p - n for p, n in zip(pos_rates, neg_rates)])

            metrics = {
                "company": company_name,
                "total_posts": total_posts,
                "badge_distribution": self._get_badge_distribution(badges),
                "total_positive_votes": total_pos,
                "total_negative_votes": total_neg,
                "support_margin": total_margin,
                "average_positive_rate": total_pos / total_posts if total_posts else 0,
                "average_negative_rate": total_neg / total_posts if total_posts else 0,
                "dominant_badge": max(set(badges), key=badges.count),
                "post_titles": posts,
                "post_scores": post_scores,
                "company_score": sum(post_scores),
                "average_post_score": sum(post_scores) / total_posts if total_posts else 0,
                "performance_rating": 0.0,
            }

            metrics["performance_rating"] = self._calculate_performance_rating(
                metrics["company_score"],
                total_posts
            )

            self.company_metrics[company_name] = metrics
            
    def _get_badge_distribution(self, badges):
        """Get distribution of badge types (Positive, Negative, Mixed)"""
        distribution = defaultdict(int)
        for badge in badges:
            distribution[badge] += 1
        return dict(distribution)
    
    def _score_post(self, row):
        """Score a single post using badge and vote balance"""
        badge = row["Badge"]
        pos = int(row["Positive Rate"])
        neg = int(row["Negative Rate"])

        base = 1.0 if badge == "Positive" else -1.0 if badge == "Negative" else 0.1
        total_votes = pos + neg
        support_factor = (pos - neg) / total_votes if total_votes else 0.0
        score = base * (1 + support_factor)
        return round(score, 4)

    def _calculate_performance_rating(self, company_score, total_posts):
        """Use total company score; optionally boost smaller sample sizes with exponential factor"""
        if self.use_exp and total_posts > 0:
            boost = math.exp(1 / total_posts)
            company_score *= boost
        return round(company_score, 4)
    
    def get_top_companies(self, limit=10, by="performance_rating"):
        """Get top companies sorted by metric"""
        sorted_metrics = sorted(
            self.company_metrics.values(),
            key=lambda x: x[by],
            reverse=True
        )
        return sorted_metrics[:limit]
    
    def get_worst_companies(self, limit=10, by="performance_rating"):
        """Get worst companies sorted by metric"""
        sorted_metrics = sorted(
            self.company_metrics.values(),
            key=lambda x: x[by]
        )
        return sorted_metrics[:limit]
    
    def generate_report(self, output_file="company_metrics.json"):
        """Generate and save comprehensive report"""
        report = {
            "summary": {
                "total_companies": len(self.company_metrics),
                "total_posts": len(self.df),
                "average_rating": self._get_average_rating()
            },
            "top_companies": self.get_top_companies(limit=20),
            "worst_companies": self.get_worst_companies(limit=20),
            "all_companies": list(self.company_metrics.values())
        }
        
        # Save to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Report saved to {output_file}")
        return report
    
    def _get_average_rating(self):
        """Get average performance rating across all companies"""
        if not self.company_metrics:
            return 0.0
        ratings = [m["performance_rating"] for m in self.company_metrics.values()]
        return sum(ratings) / len(ratings)
    
    def print_summary(self, show_all: bool = False):
        """Print a summary of company metrics; include full list when show_all is True"""
        print("\n" + "="*80)
        print("COMPANY PERFORMANCE METRICS SUMMARY")
        print("="*80)
        
        print(f"\nTotal Companies: {len(self.company_metrics)}")
        print(f"Total Posts: {len(self.df)}")
        print(f"Average Score: {self._get_average_rating():.2f}")
        
        print("\n" + "-"*80)
        print("TOP 10 COMPANIES (Best Performing)")
        print("-"*80)
        for i, company in enumerate(self.get_top_companies(10), 1):
            print(f"{i:2d}. {company['company']:<40} Score: {company['performance_rating']:8.2f} | Posts: {company['total_posts']:3d}")
        
        print("\n" + "-"*80)
        print("WORST 10 COMPANIES (Worst Performing)")
        print("-"*80)
        for i, company in enumerate(self.get_worst_companies(10), 1):
            print(f"{i:2d}. {company['company']:<40} Score: {company['performance_rating']:8.2f} | Posts: {company['total_posts']:3d}")
        
        if show_all:
            print("\n" + "-"*80)
            print("ALL COMPANIES (Score Descending)")
            print("-"*80)
            all_sorted = self.get_top_companies(limit=len(self.company_metrics))
            for i, company in enumerate(all_sorted, 1):
                print(f"{i:3d}. {company['company']:<40} Score: {company['performance_rating']:8.2f} | Posts: {company['total_posts']:3d}")

        print("\n" + "="*80 + "\n")


def CalculateMetrics(show_all: bool = False, use_exp: bool = False):
    # Initialize generator
    generator = CompanyMetricsGenerator("processed_data.csv", use_exp=use_exp)
    
    # Calculate metrics for all companies
    generator.calculate_metrics()
    
    # Print summary to console
    generator.print_summary(show_all=show_all)
    
    # Generate detailed JSON report
    report = generator.generate_report("company_metrics.json")
    
    # Optional: Print a sample company
    print("\nSample Company Metrics:")
    print("-"*80)
    sample = list(generator.company_metrics.values())[0]
    for key, value in sample.items():
        if key != "post_titles":
            print(f"  {key:<25}: {value}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Company metrics aggregator")
    parser.add_argument("--all", action="store_true", help="Print all company scores in detail")
    parser.add_argument("--exp", action="store_true", help="Apply exponential boost so fewer-post companies get a slight lift")
    args = parser.parse_args()

    CalculateMetrics(show_all=args.all, use_exp=args.exp)