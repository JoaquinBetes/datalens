import { IsIn, IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class CreateSourceDto {
  @IsString()
  @IsNotEmpty()
  name!: string;

  @IsIn(['sql', 'mongo'])
  type!: 'sql' | 'mongo';

  @IsString()
  @IsNotEmpty()
  connectionString!: string;

  @IsOptional()
  @IsString()
  database?: string;
}
