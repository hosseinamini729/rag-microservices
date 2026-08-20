import {
  Injectable,
  InternalServerErrorException,
  Logger,
} from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { catchError, firstValueFrom } from 'rxjs';

@Injectable()
export class AiService {
  private readonly logger = new Logger(AiService.name);
  private readonly aiServiceUrl: string;

  constructor(
    private readonly httpService: HttpService,
    private readonly configService: ConfigService,
  ) {
    this.aiServiceUrl = this.configService.getOrThrow<string>('AI_SERVICE_URL');
  }

  async ingestDocument(documentId: number, content: string) {
    const url = `${this.aiServiceUrl}/rag/ingest`;

    const { data } = await firstValueFrom(
      this.httpService.post(url, { document_id: documentId, content }).pipe(
        catchError((error) => {
          this.logger.error(`Failed to ingest document: ${error.message}`);
          throw new InternalServerErrorException(
            'Error communicating with AI Service',
          );
        }),
      ),
    );
    return data;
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
}
