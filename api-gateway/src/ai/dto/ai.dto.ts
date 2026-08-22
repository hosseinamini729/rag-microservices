import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';
import {
  IsInt,
  IsNotEmpty,
  IsOptional,
  IsString,
  Max,
  Min,
} from 'class-validator';

export class IngestDocumentDto {
  @ApiPropertyOptional({
    example: 'Next.js Guide',
    description: 'Optional title for the document',
  })
  @IsOptional()
  @IsString()
  title?: string;

  @ApiProperty({
    example: 'NestJS is great...',
    description: 'Text to be processed and vectorized',
  })
  @IsString()
  @IsNotEmpty()
  content!: string;
}

export class AskQuestionDto {
  @ApiProperty({
    example: 'What is NestJS?',
    description: 'User query for the RAG system',
  })
  @IsString()
  @IsNotEmpty()
  query!: string;

  @ApiPropertyOptional({
    example: 3,
    description: 'Number of texts retrieved from the vector database',
    default: 3,
  })
  @IsOptional()
  @IsInt()
  @Min(1)
  @Max(20)
  limit?: number;
}
