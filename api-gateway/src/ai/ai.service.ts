import {
  Injectable,
  InternalServerErrorException,
  Logger,
} from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { PrismaService } from '../prisma/prisma.service';
import { catchError, firstValueFrom } from 'rxjs';

@Injectable()
export class AiService {
  private readonly logger = new Logger(AiService.name);
  private readonly aiServiceUrl: string;

  constructor(
    private readonly httpService: HttpService,
    private readonly configService: ConfigService,
    private readonly prisma: PrismaService,
  ) {
    this.aiServiceUrl = this.configService.getOrThrow<string>('AI_SERVICE_URL');
  }

  async ingestDocument(content: string, title?: string) {
    // 1. First we save the document in our own PostgreSQL database (Gateway)
    const document = await this.prisma.document.create({
      data: {
        title,
        content,
      },
    });

    this.logger.log(`Document saved in DB with ID: ${document.id}`);

    // 2. Now we send the database-generated ID along with the content to Python
    const url = `${this.aiServiceUrl}/rag/ingest`;
    try {
      const { data } = await firstValueFrom(
        this.httpService.post(url, { document_id: document.id, content }),
      );
      // 3. Finally, we return both the database info and the AI result to the client
      return { document, ai_status: data };
    } catch (error: any) {
      await this.prisma.document.delete({ where: { id: document.id } });
      this.logger.error(`Failed to ingest in AI Service: ${error.message}`);
      throw new InternalServerErrorException(
        'Error communicating with AI Service; document rolled back.',
      );
    }
  }

  async askQuestion(query: string, limit: number = 3) {
    const url = `${this.aiServiceUrl}/rag/ask`;

    const { data } = await firstValueFrom(
      this.httpService.post(url, { query, limit }).pipe(
        catchError((error) => {
          this.logger.error(`Failed to ask question: ${error.message}`);
          throw new InternalServerErrorException(
            'Error communicating with AI Service',
          );
        }),
      ),
    );
    return data;
  }

  async getAllDocuments() {
    return this.prisma.document.findMany({
      orderBy: {
        createdAt: 'desc',
      },
    });
  }
}
