/**
 * Analytics Manager for Neural Semantic Compiler
 */

import {
  CompressionSession,
  AnalyticsData,
  CompressionResult,
  CompressionContext
} from '@neurosemantic/types';

export class AnalyticsManager {
  private databaseManager: any;

  constructor(databaseManager: any) {
    this.databaseManager = databaseManager;
  }

  async storeCompressionSession(result: CompressionResult, context: CompressionContext): Promise<void> {
    try {
      const session: Omit<CompressionSession, 'createdAt'> & { createdAt: string } = {
        sessionId: result.sessionId || '',
        originalText: result.originalText,
        compressedText: result.compressedText,
        originalTokens: result.originalTokens,
        compressedTokens: result.compressedTokens,
        compressionRatio: result.compressionRatio,
        qualityScore: result.qualityScore,
        engineUsed: result.engineUsed,
        processingTimeMs: result.processingTimeMs,
        contextType: context.contextType,
        createdAt: new Date().toISOString()
      };

      await this.databaseManager.run(`
        INSERT INTO compression_sessions (
          session_id, original_text, compressed_text, original_tokens, 
          compressed_tokens, compression_ratio, quality_score, engine_used, 
          processing_time_ms, context_type, domain, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      `, [
        session.sessionId,
        session.originalText,
        session.compressedText,
        session.originalTokens,
        session.compressedTokens,
        session.compressionRatio,
        session.qualityScore,
        session.engineUsed,
        session.processingTimeMs,
        session.contextType,
        context.domain,
        session.createdAt
      ]);

    } catch (error) {
      console.error('Failed to store compression session:', error);
    }
  }

  async recordFeedback(sessionId: string, rating: number, feedback?: string): Promise<void> {
    try {
      await this.databaseManager.run(`
        INSERT INTO feedback (session_id, rating, feedback_text, created_at)
        VALUES (?, ?, ?, ?)
      `, [sessionId, rating, feedback || null, new Date().toISOString()]);

    } catch (error) {
      console.error('Failed to record feedback:', error);
    }
  }

  async getAnalytics(timeframe?: { start: Date; end: Date }): Promise<AnalyticsData> {
    try {
      let whereClause = '';
      const params: any[] = [];

      if (timeframe) {
        whereClause = 'WHERE created_at BETWEEN ? AND ?';
        params.push(timeframe.start.toISOString(), timeframe.end.toISOString());
      }

      // Total sessions
      const totalSessionsResult = await this.databaseManager.query(
        `SELECT COUNT(*) as count FROM compression_sessions ${whereClause}`,
        params
      );
      const totalSessions = totalSessionsResult[0]?.count || 0;

      // Cost savings calculation
      const savingsResult = await this.databaseManager.query(`
        SELECT 
          SUM(original_tokens - compressed_tokens) as tokens_saved,
          AVG(compression_ratio) as avg_ratio,
          AVG(quality_score) as avg_quality
        FROM compression_sessions ${whereClause}
      `, params);

      const tokensSaved = savingsResult[0]?.tokens_saved || 0;
      const averageCompressionRatio = savingsResult[0]?.avg_ratio || 1.0;
      const averageQualityScore = savingsResult[0]?.avg_quality || 0;

      // Estimate cost savings (assuming $0.01 per 1K tokens for GPT-4)
      const totalCostSavings = (tokensSaved / 1000) * 0.01;

      // Sessions today
      const todayStart = new Date();
      todayStart.setHours(0, 0, 0, 0);
      const todayResult = await this.databaseManager.query(`
        SELECT COUNT(*) as count 
        FROM compression_sessions 
        WHERE created_at >= ?
      `, [todayStart.toISOString()]);
      const sessionsToday = todayResult[0]?.count || 0;

      // Top domains
      const domainsResult = await this.databaseManager.query(`
        SELECT domain, COUNT(*) as count 
        FROM compression_sessions 
        ${whereClause}
        GROUP BY domain 
        ORDER BY count DESC 
        LIMIT 10
      `, params);

      const topDomains = domainsResult.map((row: any) => ({
        domain: row.domain || 'unknown',
        count: row.count
      }));

      // Engine performance
      const engineResult = await this.databaseManager.query(`
        SELECT 
          engine_used,
          COUNT(*) as sessions,
          AVG(compression_ratio) as avg_compression,
          AVG(quality_score) as avg_quality,
          AVG(processing_time_ms) as avg_time
        FROM compression_sessions 
        ${whereClause}
        GROUP BY engine_used
      `, params);

      const enginePerformance: Record<string, Record<string, number>> = {};
      for (const row of engineResult) {
        enginePerformance[row.engine_used] = {
          sessions: row.sessions,
          avg_compression_ratio: row.avg_compression,
          avg_quality_score: row.avg_quality,
          avg_processing_time: row.avg_time
        };
      }

      return {
        totalSessions,
        totalCostSavings,
        averageCompressionRatio,
        averageQualityScore,
        totalTokensSaved: tokensSaved,
        sessionsToday,
        topDomains,
        enginePerformance
      };

    } catch (error) {
      console.error('Failed to get analytics:', error);
      return this.getEmptyAnalytics();
    }
  }

  async getSessionAnalytics(sessionId: string): Promise<CompressionSession | null> {
    try {
      const result = await this.databaseManager.query(`
        SELECT * FROM compression_sessions WHERE session_id = ?
      `, [sessionId]);

      if (result.length === 0) {
        return null;
      }

      const row = result[0];
      return {
        sessionId: row.session_id,
        originalText: row.original_text,
        compressedText: row.compressed_text,
        originalTokens: row.original_tokens,
        compressedTokens: row.compressed_tokens,
        compressionRatio: row.compression_ratio,
        qualityScore: row.quality_score,
        engineUsed: row.engine_used,
        processingTimeMs: row.processing_time_ms,
        contextType: row.context_type,
        createdAt: new Date(row.created_at)
      };

    } catch (error) {
      console.error('Failed to get session analytics:', error);
      return null;
    }
  }

  async getCompressionTrends(days: number = 30): Promise<Array<{ date: string; sessions: number; avgCompression: number; avgQuality: number }>> {
    try {
      const startDate = new Date();
      startDate.setDate(startDate.getDate() - days);

      const result = await this.databaseManager.query(`
        SELECT 
          DATE(created_at) as date,
          COUNT(*) as sessions,
          AVG(compression_ratio) as avg_compression,
          AVG(quality_score) as avg_quality
        FROM compression_sessions 
        WHERE created_at >= ?
        GROUP BY DATE(created_at)
        ORDER BY date
      `, [startDate.toISOString()]);

      return result.map((row: any) => ({
        date: row.date,
        sessions: row.sessions,
        avgCompression: row.avg_compression,
        avgQuality: row.avg_quality
      }));

    } catch (error) {
      console.error('Failed to get compression trends:', error);
      return [];
    }
  }

  async getTopPatterns(limit: number = 10): Promise<Array<{ original: string; compressed: string; usage: number; success_rate: number }>> {
    try {
      const result = await this.databaseManager.query(`
        SELECT original, compressed, frequency as usage, success_rate
        FROM patterns 
        WHERE is_active = 1 AND frequency > 0
        ORDER BY frequency DESC, success_rate DESC
        LIMIT ?
      `, [limit]);

      return result.map((row: any) => ({
        original: row.original,
        compressed: row.compressed,
        usage: row.usage,
        success_rate: row.success_rate
      }));

    } catch (error) {
      console.error('Failed to get top patterns:', error);
      return [];
    }
  }

  async generateUsageReport(): Promise<string> {
    try {
      const analytics = await this.getAnalytics();
      const trends = await this.getCompressionTrends(7); // Last 7 days
      const topPatterns = await this.getTopPatterns(5);

      const report = `
Neural Semantic Compiler Usage Report
Generated: ${new Date().toISOString()}

=== Overall Statistics ===
Total Compressions: ${analytics.totalSessions}
Total Tokens Saved: ${analytics.totalTokensSaved.toLocaleString()}
Estimated Cost Savings: $${analytics.totalCostSavings.toFixed(2)}
Average Compression Ratio: ${(analytics.averageCompressionRatio * 100).toFixed(1)}%
Average Quality Score: ${analytics.averageQualityScore.toFixed(1)}/10
Sessions Today: ${analytics.sessionsToday}

=== Top Domains ===
${analytics.topDomains.map(d => `${d.domain}: ${d.count} sessions`).join('\n')}

=== Engine Performance ===
${Object.entries(analytics.enginePerformance).map(([engine, stats]) => 
  `${engine}: ${stats.sessions} sessions, ${(stats.avg_compression_ratio * 100).toFixed(1)}% compression, ${stats.avg_quality_score.toFixed(1)} quality`
).join('\n')}

=== Recent Trends (Last 7 days) ===
${trends.map(t => `${t.date}: ${t.sessions} sessions, ${(t.avgCompression * 100).toFixed(1)}% compression`).join('\n')}

=== Top Patterns ===
${topPatterns.map(p => `"${p.original}" → "${p.compressed}" (${p.usage} uses, ${(p.success_rate * 100).toFixed(1)}% success)`).join('\n')}
      `.trim();

      return report;

    } catch (error) {
      console.error('Failed to generate usage report:', error);
      return 'Failed to generate usage report';
    }
  }

  private getEmptyAnalytics(): AnalyticsData {
    return {
      totalSessions: 0,
      totalCostSavings: 0,
      averageCompressionRatio: 1.0,
      averageQualityScore: 0,
      totalTokensSaved: 0,
      sessionsToday: 0,
      topDomains: [],
      enginePerformance: {}
    };
  }
}