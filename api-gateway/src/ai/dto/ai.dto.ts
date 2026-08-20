import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';
import { IsInt, IsNotEmpty, IsOptional, IsString, Min } from 'class-validator';

export class IngestDocumentDto {
  @ApiProperty({ example: 1, description: 'Main document ID' })
  @IsInt()
  @Min(1)
  @IsNotEmpty()
  documentId!: number;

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
  limit?: number;
}
